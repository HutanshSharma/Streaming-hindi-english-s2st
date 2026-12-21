# Fuse a finished run's word times again from the aligner spans it stored, without re-running the models.
#
#     python -m feeding_engine.refuse --run <out> --data <data> --dry-run    # what would change
#     python -m feeding_engine.refuse --run <out> --data <data>              # apply
#     python -m feeding_engine.refuse --run <out> --data <data> --switch-margin none --pad-start 0 --pad-end 0
#                                                                                         # the earliest rules
#
# qa.jsonl keeps both aligners' spans of every word with their scores, and the run keeps the 24 kHz audio, from
# which the aligners' 16 kHz copy is made again the same way (preprocessor.audio). So a change to the fusion
# rules (wordalignment/fusion.py) can be applied to a finished run: every clip with words is fused again, piece
# by piece as the run did (a stitched clip's pieces are the SEGMENTS of its transcript in --data), and these are
# rewritten from the new times:
#
# - the records' word times and sentence times (manifest.jsonl / excluded.jsonl);
# - the QA's word flags, alignment stats, review items, validation, the flags that depend on times
#   (long_word, late_first_word, word_too_long) and excluded_for (qa.jsonl, review.csv, run_stats.json);
# - the words and sentences tiers of each changed TextGrid (the aligners' own tiers do not change).
#
# Everything else stays as measured. --switch-margin none fuses with the earlier rule (always the primary
# aligner on a disagreement); --pad-start 0 --pad-end 0 leaves out the edge calibration (fusion rule 7); both
# together give back the run's first times. The run files before each change are kept in <run>/before_refuse/
# (a later change in before_refuse_<date>_<time>/).
import argparse
import collections
import json
import os
import shutil
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

from feeding_engine.attach_english import RUN_FILES
from generator.qa import MAX_WORD_S
from generator.review import review_items
from generator.textgrid import write_textgrid
from generator.validate import validate_record
from generator.writers import RunOutputs, _rows
from preprocessor.audio import ALIGN_SR, load_mono, resample
from preprocessor.text import tokenize
from preprocessor.transcript import read_transcript
from wordalignment.aligner import Alignment, _merge
from wordalignment.ctc import HOP, WordSpan
from wordalignment.fusion import PAD_END, PAD_START, SWITCH_MARGIN, fuse, silent_frames

PRIMARY, SECONDARY = "mms", "hindi_w2v2"
FRAME_S = HOP / ALIGN_SR                                  # the aligners' frame, as they compute it
TIME_FLAGS = ("long_word", "late_first_word", "word_too_long")
FLAG_ORDER = ("asr_failed", "asr_mismatch", "aligner_disagreement", "unaligned_words", "long_word", "low_score_words",
              "over_60s", "clipping", "long_edge_silence", "digit_count_mismatch", "late_first_word", "word_too_long",
              "hindi_digit_reading", "missing_translation", "translation_issues", "translation_unclear")


# The transcript's pieces with words. Read again if the file is caught mid-write (prepare_text may be
# rewriting transcripts while this runs): the pieces must hold exactly the clip's words.
def _segments(data, clip_id, n_words, n_pieces):
    path = os.path.join(data, "transcript", clip_id + ".txt")
    for _ in range(10):
        try:
            pieces = [s for s in read_transcript(path).segments if s["n_words"]]
            if sum(s["n_words"] for s in pieces) == n_words and (n_pieces is None or len(pieces) == n_pieces):
                return pieces
        except (OSError, ValueError, KeyError, IndexError):
            pass
        time.sleep(0.5)
    raise RuntimeError(f"{path}: its SEGMENTS do not match the run's {n_words} words")


# The aligner's own value of a time stored to the ms: a whole number of frames times FRAME_S, as the
# aligner computed it. Fusion compares differences with an 80 ms tolerance, and a difference of exactly
# 80 ms must fall on the same side as in the run.
def _frame_time(t):
    k = round(t / FRAME_S)
    return k * FRAME_S if abs(k * FRAME_S - t) < 0.0006 else t


# New (times, word flags, stats) for one clip, fused as the run did, with the given switch margin.
def fuse_clip(job):
    record, aligners, stats, run, data, settings, margin, pad_start, pad_end = job
    words = [w["w"] for w in record["hi_words"]]
    spans = {name: [None if x is None else WordSpan(x["start"], x["end"], x["score"], 0) for x in aligners[name]]
             for name in (PRIMARY, SECONDARY)}
    samples, sr = load_mono(os.path.join(run, record["audio"]))
    wave, duration = resample(samples, sr, ALIGN_SR), record["duration"]
    tolerance, min_word_s = settings.get("tolerance", 0.08), settings.get("min_word_s", 0.02)
    if "n_segments" not in stats:                         # aligned as one piece (WordAligner.align)
        spans = {name: [None if x is None else replace(x, start=_frame_time(x.start), end=_frame_time(x.end))
                        for x in s] for name, s in spans.items()}
        times, flags, new_stats = fuse(spans[PRIMARY], spans[SECONDARY], duration, tolerance, min_word_s,
                                       silent=silent_frames(wave, ALIGN_SR), switch_margin=margin,
                                       pad_start=pad_start, pad_end=pad_end)
        return record["id"], times, flags, new_stats
    parts, first = [], 0                                  # stitched: piece by piece (WordAligner.align_segments)
    for seg in _segments(data, record["id"], len(words), stats["n_segments"]):
        a, b = int(round(seg["start"] * ALIGN_SR)), min(len(wave), int(round(seg["end"] * ALIGN_SR)))
        k = slice(first, first + seg["n_words"])
        first += seg["n_words"]
        local = {name: [None if x is None else replace(x, start=_frame_time(x.start - seg["start"]),
                                                      end=_frame_time(x.end - seg["start"])) for x in s[k]]
                 for name, s in spans.items()}
        piece_duration = min(seg["end"], duration) - seg["start"]
        times, flags, piece_stats = fuse(local[PRIMARY], local[SECONDARY], piece_duration, tolerance, min_word_s,
                                         silent=silent_frames(wave[a:b], ALIGN_SR), switch_margin=margin,
                                         pad_start=pad_start, pad_end=pad_end)
        parts.append((seg["start"], Alignment(words[k], times, flags, piece_stats, local, "", "", "", [], piece_duration)))
    merged = _merge(parts, words, duration, "", "")
    return record["id"], merged.times, merged.word_flags, merged.stats


def _apply(record, qa, times, word_flags, stats, run, exclude, max_word_s):
    words = [w["w"] for w in record["hi_words"]]
    for w, (s, e) in zip(record["hi_words"], times):
        w["start"], w["end"] = s, e
    first = 0
    for sentence in record["sentences"]:
        n = len(tokenize(sentence["hi_text"]))
        span = times[first:first + n]
        first += n
        sentence["hi_start"], sentence["hi_end"] = (span[0][0], span[-1][1]) if span else (0.0, 0.0)
    qa["alignment_stats"] = stats
    qa["word_flags"] = [{"i": i, "w": w, "flags": f} for i, (w, f) in enumerate(zip(words, word_flags)) if f]
    qa["review"] = review_items(words, times, record["duration"], qa.get("asr_text", ""))
    raised = {"long_word": stats["n_long_word"] > 0, "late_first_word": bool(times) and times[0][0] > 5,
              "word_too_long": any(e - s > max_word_s for s, e in times)}
    flags = [f for f in qa["flags"] if f not in TIME_FLAGS] + [f for f in TIME_FLAGS if raised[f]]
    order = {f: i for i, f in enumerate(FLAG_ORDER)}
    qa["flags"] = sorted(flags, key=lambda f: order.get(f, len(order)))
    qa["validation_problems"] = validate_record(record, run)
    qa["excluded_for"] = sorted(exclude & set(qa["flags"])) + (["validation"] if qa["validation_problems"] else [])


def _write_textgrid(run, record, qa):
    words = [w["w"] for w in record["hi_words"]]
    tiers = {"words": [(w["start"], w["end"], w["w"]) for w in record["hi_words"]],
             "sentences": [(s["hi_start"], s["hi_end"], s["hi_text"]) for s in record["sentences"]]}
    for name, spans in qa["aligners"].items():
        tiers[name] = [(x["start"], x["end"], w) for w, x in zip(words, spans) if x]
    write_textgrid(os.path.join(run, "textgrids", f"{record['id']}.TextGrid"), record["duration"], tiers)


def refuse(run, data, margin=SWITCH_MARGIN, dry_run=False, workers=8, pad_start=PAD_START, pad_end=PAD_END):
    with open(os.path.join(run, "run_stats.json"), encoding="utf-8") as f:
        stats = json.load(f)
    settings = stats["settings"]
    exclude = set(settings["exclude_flags"])
    max_word_s = settings.get("max_word_s", MAX_WORD_S)
    records = {row["id"]: row for row in _rows(os.path.join(run, "manifest.jsonl"))}
    records.update({row["record"]["id"]: row["record"] for row in _rows(os.path.join(run, "excluded.jsonl"))})
    qas = list(_rows(os.path.join(run, "qa.jsonl")))
    jobs = [(records[q["id"]], q["aligners"], q.get("alignment_stats") or {}, run, data, settings, margin,
             pad_start, pad_end)
            for q in qas if q["id"] in records and records[q["id"]].get("hi_words") and q.get("aligners")]

    started, fused = time.time(), {}
    with Pool(workers) as pool:
        for n, (clip_id, times, word_flags, clip_stats) in enumerate(pool.imap_unordered(fuse_clip, jobs, chunksize=20), 1):
            fused[clip_id] = (times, word_flags, clip_stats)
            if n % 2000 == 0:
                print(f"  fused {n}/{len(jobs)} clips, {time.time() - started:.0f} s", flush=True)

    changes, moved = collections.Counter(), collections.Counter()
    changed_ids = set()
    for q in qas:
        if q["id"] not in fused:
            continue
        record = records[q["id"]]
        times = fused[q["id"]][0]
        old = [(w["start"], w["end"]) for w in record["hi_words"]]
        diff = sum(tuple(a) != tuple(b) for a, b in zip(old, times))
        changes["words with new times"] += diff
        changes["clips with new times"] += diff > 0
        changes["words on the second aligner"] += fused[q["id"]][2].get("n_second_aligner_chosen", 0)
        if diff:
            changed_ids.add(q["id"])
    summary = {"switch_margin": margin, "pad_start": pad_start, "pad_end": pad_end, "clips_fused": len(fused),
               "changes": dict(changes)}
    if dry_run:
        return summary

    work = os.path.join(run, "refuse_work")
    shutil.rmtree(work, ignore_errors=True)
    outputs = RunOutputs(work)
    for q in qas:
        record = records.pop(q["id"], None)
        if record is None:
            continue
        if q["id"] in fused:
            before = sorted(q["excluded_for"])
            _apply(record, q, *fused[q["id"]], run, exclude, max_word_s)
            if sorted(q["excluded_for"]) != before:
                moved[f"{'held back' if before else 'kept'} -> {'held back' if q['excluded_for'] else 'kept'}"] += 1
            if q["id"] in changed_ids:
                _write_textgrid(run, record, q)
        outputs.add(record, q)
    outputs.close()

    backup = os.path.join(run, "before_refuse")
    if os.path.isdir(backup):
        backup += time.strftime("_%Y%m%d_%H%M%S")
    os.makedirs(backup)
    for name in RUN_FILES:
        if os.path.isfile(os.path.join(run, name)):
            shutil.copy2(os.path.join(run, name), os.path.join(backup, name))
    stats.update({"records": outputs.kept, "excluded": outputs.excluded, "hours": round(outputs.hours, 3),
                  "flag_counts": outputs.flag_counts,
                  "refused": {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "switch_margin": margin,
                              "pad_start": pad_start, "pad_end": pad_end,
                              "changes": dict(changes), "moved": dict(moved), "backup": backup}})
    for name in RUN_FILES[:4]:
        os.replace(os.path.join(work, name), os.path.join(run, name))
    with open(os.path.join(run, "run_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    os.rmdir(work)
    summary.update({"moved": dict(moved), "manifest_records": outputs.kept, "manifest_hours": round(outputs.hours, 2),
                    "held_back": outputs.excluded, "backup": backup})
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.refuse",
                                description="Fuse a finished run's word times again from the aligner spans it stored, without re-running the models.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, help="the finished run folder to update")
    p.add_argument("--data", required=True, help="the data folder the run was made from (stitched clips' SEGMENTS)")
    p.add_argument("--switch-margin", default=str(SWITCH_MARGIN),
                   help=f'switch a disagreeing run to the second aligner at this silence margin (default {SWITCH_MARGIN}); '
                        '"none": always the primary, the earlier rule')
    p.add_argument("--pad-start", type=float, default=PAD_START,
                   help=f"seconds every word start moves earlier, into free time (default {PAD_START}; 0: off)")
    p.add_argument("--pad-end", type=float, default=PAD_END,
                   help=f"seconds every word end moves later, into free time (default {PAD_END}; 0: off)")
    p.add_argument("--dry-run", action="store_true", help="only count what would change")
    p.add_argument("--workers", type=int, default=8)
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    margin = None if args.switch_margin.lower() == "none" else float(args.switch_margin)
    print(json.dumps(refuse(args.run, args.data, margin, args.dry_run, args.workers, args.pad_start, args.pad_end),
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
