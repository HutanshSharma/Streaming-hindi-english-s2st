# Check manifest records against every dataset rule.
#
#     python -m generator.validate out/parta/manifest.jsonl
#
# Audio paths are resolved relative to the manifest's folder unless --root is given.
# Exit code 1 when any record fails.
import argparse
import json
import os
import sys

import soundfile as sf

from preprocessor.text import FINAL_PUNCT, has_figures, tokenize

MAX_CLIP_S = 60.0
REQUIRED = ("id", "audio", "duration", "source", "sentences", "hi_words", "translation_method")
SOURCE_REQUIRED = ("corpus", "source_file", "start", "end", "synthetic")


# Problems with one record, as readable strings; an empty list means it passes.
# sentences and hi_words may both be empty (a clip without transcribable speech), not one alone.
def validate_record(record, root):
    problems = [f"missing {k}" for k in REQUIRED
                if k not in record or record[k] in (None, "", {}) or (record[k] == [] and k not in ("sentences", "hi_words"))]
    if problems:
        return problems
    if bool(record["sentences"]) != bool(record["hi_words"]):
        problems.append("sentences and hi_words must both be empty or both be filled")
    problems += _check_audio(record, root)
    problems += _check_source(record["source"])
    problems += _check_words(record["hi_words"], record["duration"])
    problems += _check_sentences(record["sentences"], record["duration"])
    sentence_words = [w for s in record["sentences"] for w in tokenize(s.get("hi_text", ""))]
    if [w.get("w") for w in record["hi_words"]] != sentence_words:
        problems.append("hi_words do not match the words of the sentences' hi_text")
    return problems


def _check_audio(record, root):
    path, duration = os.path.join(root, record["audio"]), record["duration"]
    problems = []
    if not os.path.isfile(path):
        return ["audio file missing"]
    info = sf.info(path)
    if (info.format, info.subtype, info.samplerate, info.channels) != ("WAV", "PCM_16", 24000, 1):
        problems.append(f"audio is {info.format}/{info.subtype}/{info.samplerate} Hz/{info.channels} ch, "
                        f"not WAV/PCM_16/24000 Hz/1 ch")
    if abs(info.frames / info.samplerate - duration) > 0.002:
        problems.append(f"duration {duration} but the file is {info.frames / info.samplerate:.3f} s")
    if duration > MAX_CLIP_S + 1e-6:
        problems.append(f"clip longer than {MAX_CLIP_S:.0f} s")
    return problems


# One source entry, or a list of them for a clip stitched from several recordings.
def _check_source(source):
    if isinstance(source, list):
        return [f"source[{i}]: {p}" for i, entry in enumerate(source) for p in _check_source(entry)]
    if not isinstance(source, dict):
        return ["source is neither an object nor a list"]
    problems = [f"source.{k} empty" for k in SOURCE_REQUIRED if source.get(k) in (None, "")]
    if "start" in source and "end" in source and not source["start"] < source["end"]:
        problems.append("source.start is not before source.end")
    return problems


def _check_words(words, duration):
    problems, previous_end = [], 0.0
    for i, w in enumerate(words):
        if not w.get("w"):
            problems.append(f"hi_words[{i}] has no word")
        s, e = w.get("start"), w.get("end")
        if s is None or e is None or s < 0 or e > duration + 1e-6 or not s < e:
            problems.append(f"hi_words[{i}] has bad times {s}-{e}")
            continue
        if s < previous_end - 1e-9:
            problems.append(f"hi_words[{i}] overlaps the previous word")
        previous_end = e
    return problems


def _check_sentences(sentences, duration):
    problems, previous_end = [], 0.0
    for i, s in enumerate(sentences):
        text = s.get("hi_text", "")
        if not text:
            problems.append(f"sentence {i} has no hi_text")
            continue
        if not text.endswith(FINAL_PUNCT):
            problems.append(f"sentence {i} lacks sentence-final punctuation")
        if has_figures(text):
            problems.append(f"sentence {i} contains digits or Latin letters")
        if not s.get("en_text"):
            problems.append(f"sentence {i} has no en_text")
        start, end = s.get("hi_start"), s.get("hi_end")
        if start is None or end is None or start < 0 or end > duration + 1e-6 or not start <= end:
            problems.append(f"sentence {i} has bad times {start}-{end}")
        elif start < previous_end - 1e-9:
            problems.append(f"sentence {i} starts before the previous sentence ends")
        else:
            previous_end = end
    return problems


def validate_manifest(path, root=None):
    root = root or os.path.dirname(os.path.abspath(path))
    seen, problems, count = set(), {}, 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            record = json.loads(line)
            count += 1
            found = validate_record(record, root)
            if record.get("id") in seen:
                found.append("duplicate id")
            seen.add(record.get("id"))
            if found:
                problems[record.get("id")] = found
    return {"records": count, "failing": len(problems), "problems": problems}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check manifest records against every dataset rule.")
    parser.add_argument("manifest")
    parser.add_argument("--root", help="folder the 'audio' paths are relative to (default: the manifest's folder)")
    parser.add_argument("--show", type=int, default=20, help="how many failing records to print")
    args = parser.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    result = validate_manifest(args.manifest, args.root)
    print(json.dumps({"records": result["records"], "failing": result["failing"]}))
    for clip_id, found in list(result["problems"].items())[: args.show]:
        print(f"{clip_id}: " + "; ".join(found))
    sys.exit(1 if result["failing"] else 0)


if __name__ == "__main__":
    main()
