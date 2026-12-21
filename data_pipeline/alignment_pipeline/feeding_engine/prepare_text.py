# Punctuate and translate the transcripts that need it, in place.
#
#     python -m feeding_engine.prepare_text                 # every transcript in data/transcript
#     python -m feeding_engine.prepare_text --ids domain-0002b62ca3c1 --redo
#
# Imported public clips have Hindi words only: no punctuation, no English. Two steps turn
# them into what the pipeline needs, and both write back into data/transcript/<id>.txt:
#
#   1. punctuate   preprocessor.punctuation   words -> sentences, one per HINDI line. No word
#                                             changes, so SEGMENTS (stitched clips) stay valid.
#   2. translate   preprocessor.sarvam_translate   one ENGLISH line per HINDI line: Sarvam-Translate,
#                                             a whole clip per prompt (the default; needs a GPU).
#                  preprocessor.translation   --translator indictrans2: IndicTrans2, sentence by sentence.
#
#     python -m feeding_engine.prepare_text --data <data> --skip-punctuation   # translate only
#     python -m feeding_engine.prepare_text --data <data> --recheck            # check again, no model
#     python -m feeding_engine.prepare_text --data <data> --fallback           # IndicTrans2 for lines that need it
#
# Every model output is also kept in <data>/translation_archive.jsonl. --recheck applies the
# current checks to all machine translations and rewrites their `translation_issues` headers,
# so a check added later reaches clips translated earlier.
#
# The transcript files are the archive: once a clip has its ENGLISH section, rebuilding the
# dataset never calls a model for its text again, which keeps the rebuild repeatable.
#
# - A transcript with an ENGLISH section is left alone (team recordings). --retranslate translates the
#   machine translations again (after the translator changed); human English is never touched. --redo starts again
#   from the words, but only for transcripts this tool made (they carry a `punctuation:`
#   header); a human translation is never overwritten.
# - Step 1 writes each file as it goes and marks it with a `punctuation:` header; step 2 works
#   in groups of clips. An interrupted run continues where it stopped.
# - A sentence whose translation fails its checks even after being split further is recorded in
#   the header as `translation_issues:`; the pipeline holds such a clip back until a person has
#   fixed the ENGLISH line and removed that header line.
# - Every flagged sentence is also listed in <data>/prepare_text_report.jsonl.
# - An English line that still holds letters of another script after Sarvam-Translate (a word it copied or
#   half-transliterated, "Khसरा"), or that does not say a spoken fraction of the Hindi (सवा दस 10:15, पौने नौ 8:45), is
#   translated again by IndicTrans2, sentence by sentence; the new line is kept only under the rules of `fallback`, and
#   the header's translation_method names the lines it replaced. This runs at the end of every Sarvam translation step
#   and on its own with --fallback (for English already written; --script-fallback is the older name).
import argparse
import glob
import json
import os
import sys
import time

from preprocessor.punctuation import FINAL, Punctuator, existing_marks, merge_marks, sentences_from
from preprocessor.text import tokenize
from preprocessor.transcript import read_transcript, write_transcript
from preprocessor.translation import (Translator, check_english, english_numbers, foreign_letters, fraction_issues,
                                      issues)

RETRY_MAX_WORDS = 12          # a sentence that came out as romanised Hindi is split this small and retried


def _transcripts(data, ids):
    wanted = set(ids) if ids else None
    for path in sorted(glob.glob(os.path.join(data, "transcript", "*.txt"))):
        if wanted is None or os.path.splitext(os.path.basename(path))[0] in wanted:
            yield path


def _save(t, hindi, english=None, header=None):
    write_transcript(t.path, hindi, english=english, header=header if header is not None else t.header,
                     segments=t.segments)


def punctuate(paths, device, max_words, redo):
    todo = []
    for path in paths:
        t = read_transcript(path)
        ours = "punctuation" in t.header                       # made by this tool before
        if t.has_speech and not t.hinglish and ((redo and ours) or (not t.english and not ours)):
            todo.append(t)
    print(f"1/2 punctuate: {len(todo)} transcripts")
    if not todo:
        return
    model, started = Punctuator(device), time.time()
    for n, t in enumerate(todo, 1):
        words, corpus_marks = existing_marks(" ".join(t.hindi))
        if words != [w for line in t.hindi for w in tokenize(line)]:
            raise ValueError(f"{t.clip_id}: words changed while reading existing punctuation")
        sentences = sentences_from(words, merge_marks(corpus_marks, model.marks(words)), max_words)
        header = {k: v for k, v in t.header.items()
                  if k not in ("translation_method", "translation_issues", "translation_unclear")}
        header["punctuation"] = f"{model.source}; sentences of at most {max_words} words, split at commas"
        _save(t, sentences, header=header)                      # drops any ENGLISH: it no longer lines up
        if n % 500 == 0 or n == len(todo):
            print(f"  [{n}/{len(todo)}] {time.time() - started:.0f} s", flush=True)
    del model


# Split one sentence at its commas into pieces of at most max_words words (words unchanged).
def _resplit(sentence, max_words):
    words, marks = existing_marks(sentence)
    return sentences_from(words, marks, max_words)


def translate(paths, device, group, report_path):
    todo = [t for t in (read_transcript(p) for p in paths) if t.has_speech and not t.english]
    print(f"2/2 translate: {len(todo)} transcripts")
    if not todo:
        return
    model, started, n_sentences, n_flagged = Translator(device), time.time(), 0, 0
    method = f"machine: {model.source}, sentence by sentence, digit strings protected; not reviewed"
    with open(report_path, "a", encoding="utf-8") as report:
        for g in range(0, len(todo), group):
            clips = todo[g:g + group]
            hindi = {t.clip_id: list(t.hindi) for t in clips}
            flat = [(t.clip_id, i) for t in clips for i in range(len(t.hindi))]
            english = dict(zip(flat, model.translate([hindi[c][i] for c, i in flat])))

            # Sentences that came out as romanised Hindi: split them smaller and translate the pieces.
            retry = [(c, i) for c, i in flat if "not English" in issues(hindi[c][i], english[c, i])
                     and len(_resplit(hindi[c][i], RETRY_MAX_WORDS)) > 1]
            pieces = {key: _resplit(hindi[key[0]][key[1]], RETRY_MAX_WORDS) for key in retry}
            flat_pieces = [(key, k) for key in retry for k in range(len(pieces[key]))]
            piece_english = dict(zip(flat_pieces, model.translate([pieces[key][k] for key, k in flat_pieces])))

            for t in clips:
                lines_hi, lines_en, problems = [], [], []
                for i, sentence in enumerate(hindi[t.clip_id]):
                    key = (t.clip_id, i)
                    parts = [(pieces[key][k], piece_english[key, k]) for k in range(len(pieces[key]))] if key in pieces \
                        else [(sentence, english[key])]
                    for hi, en in parts:
                        found = check_english(hi, en)
                        if found:
                            problems.append(f"s{len(lines_hi)} {', '.join(found)}")
                            report.write(json.dumps({"id": t.clip_id, "sentence": len(lines_hi), "issues": found,
                                                     "hi": hi, "en": en}, ensure_ascii=False) + "\n")
                        lines_hi.append(hi)
                        lines_en.append(en or "[translation missing]")
                if [w for s in lines_hi for w in tokenize(s)] != [w for s in t.hindi for w in tokenize(s)]:
                    raise ValueError(f"{t.clip_id}: words changed while splitting sentences")
                header = {k: v for k, v in t.header.items() if k not in ("translation_issues", "translation_unclear")}
                header["translation_method"] = method
                if problems:
                    header["translation_issues"] = "; ".join(problems)
                    n_flagged += 1
                _save(t, lines_hi, english=lines_en, header=header)
                n_sentences += len(lines_hi)
            report.flush()
            done = min(g + group, len(todo))
            print(f"  [{done}/{len(todo)}] {n_sentences} sentences, {n_flagged} clips flagged, {time.time() - started:.0f} s", flush=True)
    del model


# Step 2 with Sarvam-Translate: a whole clip per prompt, the Hindi lines kept exactly as they are.
#
# Clips are taken longest first, so the slowest part and any memory limit show at the start and
# the time estimate only gets better. Each group is written to the transcript files and to the
# archive as soon as it is done.
def translate_clips(paths, device, group, report_path, archive_path, batch_size, bits, retranslate=False):
    from preprocessor.sarvam_translate import ClipTranslator
    # --retranslate redoes machine translations made before the current guards; one made with them is kept,
    # so an interrupted run continues where it stopped.
    todo = [t for t in (read_transcript(p) for p in paths) if t.has_speech and (not t.english or (
        retranslate and t.header.get("translation_method", "").startswith("machine")
        and "amounts protected (rev 3)" not in t.header.get("translation_method", "")))]
    print(f"2/2 translate: {len(todo)} transcripts")
    if not todo:
        return
    todo.sort(key=lambda t: -sum(len(line) for line in t.hindi))
    total_words = sum(len(tokenize(line)) for t in todo for line in t.hindi)
    model, started = ClipTranslator(device, batch_size, bits), time.time()
    guards = "letter codes, digit strings and amounts protected (rev 3), lines failing a check retried with beam search"
    method = {"clip": f"machine: {model.source}, whole clip with numbered lines, {guards}; not reviewed",
              "sentence": f"machine: {model.source}, sentence by sentence, {guards}; not reviewed"}
    n_words = n_sentences = n_flagged = n_by_sentence = 0
    with open(report_path, "a", encoding="utf-8") as report, open(archive_path, "a", encoding="utf-8") as archive:
        for g in range(0, len(todo), group):
            clips = todo[g:g + group]
            for t, result in zip(clips, model.translate_clips([list(t.hindi) for t in clips])):
                english, problems = [], []
                for i, (hi, en) in enumerate(zip(t.hindi, result["english"])):
                    found = check_english(hi, en)
                    if found:
                        problems.append(f"s{i} {', '.join(found)}")
                        report.write(json.dumps({"id": t.clip_id, "sentence": i, "issues": found, "hi": hi, "en": en},
                                                ensure_ascii=False) + "\n")
                    english.append(en or "[translation missing]")
                header = {k: v for k, v in t.header.items() if k not in ("translation_issues", "translation_unclear")}
                header["translation_method"] = method[result["how"]]
                if problems:
                    header["translation_issues"] = "; ".join(problems)
                    n_flagged += 1
                archive.write(json.dumps({"id": t.clip_id, "how": result["how"], "model": model.source, "hindi": list(t.hindi),
                                          "model_input": result["input"], "raw": result["raw"], "english": english,
                                          "retried": result["retried"], "issues": problems}, ensure_ascii=False) + "\n")
                _save(t, list(t.hindi), english=english, header=header)
                n_sentences += len(english)
                n_words += sum(len(tokenize(line)) for line in t.hindi)
                n_by_sentence += result["how"] == "sentence"
            report.flush()
            archive.flush()
            done, elapsed = min(g + group, len(todo)), time.time() - started
            left = elapsed / n_words * (total_words - n_words) if n_words else 0
            print(f"  [{done}/{len(todo)}] {n_sentences} sentences, {n_by_sentence} clips sentence by sentence, {n_flagged} clips flagged, "
                  f"{model.tokens_per_s:.0f} tok/s, {elapsed / 60:.0f} min, about {left / 60:.0f} min left", flush=True)
    del model
    import torch
    torch.cuda.empty_cache()                                 # Sarvam out of the GPU before IndicTrans2 comes in
    fallback([t.path for t in todo], device, report_path, archive_path)


# True for an English line IndicTrans2 is asked to redo: letters of another script, or a spoken fraction
# (सवा / साढ़े / पौने / डेढ़ / ढाई) the English does not say.
def _needs_fallback(hindi, english):
    return bool(foreign_letters(english) or fraction_issues(hindi, english))


# True when IndicTrans2's line `new` may replace Sarvam-Translate's `old` (see fallback).
def _fallback_takes(hindi, old, new):
    if not new or not all(c.isascii() for c in new if c.isalpha()):
        return False
    found_old, found_new = check_english(hindi, old), check_english(hindi, new)
    if len(found_new) >= len(found_old):
        return False
    if fraction_issues(hindi, old):                      # the fix must get the fraction right
        return not fraction_issues(hindi, new)
    numbers = lambda text: sorted(repr(v) for v in english_numbers(text) if v != 1)     # "the famous one": not a number
    return numbers(new) == numbers(old)                 # a script fix must not change a number


# English lines IndicTrans2 is asked to redo, sentence by sentence: lines that still hold letters of another
# script (a word Sarvam-Translate copied or half-transliterated: "Khसरा", "Amazon লেনদেন"), and lines that do not
# say a spoken fraction of the Hindi (सवा दस 10:15, साढ़े दस 10:30, पौने नौ 8:45, डेढ़ 1½; Sarvam wrote "10:30" for सवा
# दस and "9:45" for पौने नौ). IndicTrans2's output vocabulary is built for English, so it translates or romanises such
# words. A line it turns into romanised Hindi is translated again in pieces split at its commas (as the IndicTrans2
# path does), the pieces joined into one line, so the Hindi sentence stays as it is. The new line is kept when it has
# fewer issues than the old one (the rule of the beam-search retry) and plain ASCII letters only; a fraction fix must
# then say the fraction, and a script fix must keep exactly the numbers of the old line: Sarvam's numbers come from
# the protected figures, while IndicTrans2 misreads dialect number words ("दो हज़ार तेरा", 2013, came back as "two
# thousand and three"). Then every line of the transcript is checked again, and the `translation_issues` header says
# what still fails (the pipeline holds that clip back). Machine translations only; a human translation is never
# touched. The replaced lines are named in `translation_method` and archived.
def fallback(paths, device, report_path, archive_path):
    todo = []
    for path in paths:
        t = read_transcript(path)
        if t.english and t.header.get("translation_method", "").startswith("machine"):
            lines = [i for i, (hi, en) in enumerate(zip(t.hindi, t.english)) if _needs_fallback(hi, en)]
            if lines:
                todo.append((t, lines))
    print(f"fallback: {sum(len(lines) for _, lines in todo)} English lines in another script or without a spoken "
          f"fraction, {len(todo)} transcripts")
    if not todo:
        return
    model = Translator(device)
    keys = [(n, i) for n, (t, lines) in enumerate(todo) for i in lines]
    hindi = {(n, i): todo[n][0].hindi[i] for n, i in keys}
    candidate = dict(zip(keys, model.translate([hindi[key] for key in keys])))
    # Lines that came out as romanised Hindi: translate the pieces between commas and join them.
    retry = [key for key in keys if "not English" in issues(hindi[key], candidate[key])
             and len(_resplit(hindi[key], RETRY_MAX_WORDS)) > 1]
    pieces = {key: _resplit(hindi[key], RETRY_MAX_WORDS) for key in retry}
    flat = [(key, k) for key in retry for k in range(len(pieces[key]))]
    piece_english = dict(zip(flat, model.translate([pieces[key][k] for key, k in flat])))
    for key in retry:
        joined = " ".join(piece_english[key, k] for k in range(len(pieces[key])))
        if len(check_english(hindi[key], joined)) < len(check_english(hindi[key], candidate[key])):
            candidate[key] = joined
    n_kept = n_flagged = 0
    with open(report_path, "a", encoding="utf-8") as report, open(archive_path, "a", encoding="utf-8") as archive:
        for n, (t, lines) in enumerate(todo):
            new, replaced = list(t.english), []
            for i in lines:
                line = candidate[n, i]
                if _fallback_takes(t.hindi[i], t.english[i], line):
                    new[i] = line
                    replaced.append(i)
            problems = []
            for i, (hi, en) in enumerate(zip(t.hindi, new)):
                found = check_english(hi, en)
                if found:
                    problems.append(f"s{i} {', '.join(found)}")
                    report.write(json.dumps({"id": t.clip_id, "sentence": i, "issues": found, "hi": hi, "en": en},
                                            ensure_ascii=False) + "\n")
            header = {k: v for k, v in t.header.items() if k != "translation_issues"}
            if replaced:
                header["translation_method"] = (t.header["translation_method"] + "; sentence"
                                                + ("s " if len(replaced) > 1 else " ") + ", ".join(str(i) for i in replaced)
                                                + f" translated again by {model.source}, because the English kept"
                                                  " another script or lost a spoken fraction")
            if problems:
                header["translation_issues"] = "; ".join(problems)
                n_flagged += 1
            archive.write(json.dumps({"id": t.clip_id, "how": "fallback", "model": model.source,
                                      "hindi": list(t.hindi), "lines": lines, "replaced": replaced,
                                      "before": [t.english[i] for i in lines],
                                      "candidates": [candidate[n, i] for i in lines], "english": new,
                                      "translation_method": header["translation_method"]}, ensure_ascii=False) + "\n")
            _save(t, list(t.hindi), english=new, header=header)
            n_kept += len(replaced)
    print(f"  {n_kept} lines replaced, {n_flagged} transcripts still flagged")
    del model


# Check every machine translation again with the current rules and rewrite the
# `translation_issues` headers and the report. No model runs. Human translations are not touched.
def recheck(paths, report_path):
    n_clips = n_sentences = n_flagged = changed = 0
    kinds = {}
    with open(report_path + ".tmp", "w", encoding="utf-8") as report:
        for path in paths:
            t = read_transcript(path)
            if not t.english or not t.header.get("translation_method", "").startswith("machine"):
                continue
            n_clips += 1
            problems = []
            for i, (hi, en) in enumerate(zip(t.hindi, t.english)):
                found = check_english(hi, en)
                n_sentences += 1
                if found:
                    problems.append(f"s{i} {', '.join(found)}")
                    for kind in found:
                        kinds[kind.split(" (")[0]] = kinds.get(kind.split(" (")[0], 0) + 1
                    report.write(json.dumps({"id": t.clip_id, "sentence": i, "issues": found, "hi": hi, "en": en},
                                            ensure_ascii=False) + "\n")
            n_flagged += bool(problems)
            text = "; ".join(problems)
            if text != t.header.get("translation_issues", ""):
                header = {k: v for k, v in t.header.items() if k != "translation_issues"}
                if text:
                    header["translation_issues"] = text
                _save(t, list(t.hindi), english=list(t.english), header=header)
                changed += 1
    os.replace(report_path + ".tmp", report_path)
    print(json.dumps({"machine_translated_clips": n_clips, "sentences": n_sentences, "clips_flagged": n_flagged,
                      "headers_changed": changed, "flags_by_kind": kinds}, ensure_ascii=False, indent=1))


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.prepare_text",
                                description="Punctuate and translate the transcripts that need it, in place.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", default="data", help="folder holding transcript/")
    p.add_argument("--ids", nargs="*", help="only these clip ids")
    p.add_argument("--device", default="cuda")
    p.add_argument("--max-words", type=int, default=40, help="longer sentences are split at their commas")
    p.add_argument("--group", type=int, default=300, help="clips translated together before their files are written")
    p.add_argument("--redo", action="store_true",
                   help="punctuate and translate again the transcripts this tool made (never a human translation)")
    p.add_argument("--skip-translation", action="store_true")
    p.add_argument("--skip-punctuation", action="store_true", help="translate only; the Hindi lines stay as they are")
    p.add_argument("--translator", choices=("sarvam", "indictrans2"), default="sarvam",
                   help="sarvam: Sarvam-Translate, a whole clip per prompt (default, needs a GPU); "
                        "indictrans2: IndicTrans2, sentence by sentence")
    p.add_argument("--batch-size", type=int, default=8, help="sarvam: prompts generated together")
    p.add_argument("--bits", type=int, choices=(4, 8, 16), default=4, help="sarvam: weight precision (4 fits an 8 GB GPU)")
    p.add_argument("--retranslate", action="store_true",
                   help="sarvam: translate machine-translated transcripts again (a human translation is never touched)")
    p.add_argument("--recheck", action="store_true",
                   help="only check the machine translations again with the current rules (no model runs)")
    p.add_argument("--fallback", "--script-fallback", dest="fallback", action="store_true",
                   help="only give IndicTrans2 the machine-translated English lines left in another script or "
                        "without a spoken fraction of the Hindi")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    paths = list(_transcripts(args.data, args.ids))
    if args.recheck:
        recheck(paths, os.path.join(args.data, "prepare_text_report.jsonl"))
        return
    if args.fallback:
        fallback(paths, args.device, os.path.join(args.data, "prepare_text_report.jsonl"),
                        os.path.join(args.data, "translation_archive.jsonl"))
        return
    if not args.skip_punctuation:
        punctuate(paths, args.device, args.max_words, args.redo)
        import torch
        torch.cuda.empty_cache()
    report = os.path.join(args.data, "prepare_text_report.jsonl")
    if args.skip_translation:
        return
    if args.translator == "sarvam":
        translate_clips(paths, args.device, min(args.group, 64), report, os.path.join(args.data, "translation_archive.jsonl"),
                        args.batch_size, args.bits, args.retranslate)
    else:
        translate(paths, args.device, args.group, report)


if __name__ == "__main__":
    main()
