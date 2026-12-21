# Build the folder that gets uploaded: manifest.jsonl and the WAVs it names, nothing else.
#
#     python -m generator.export --run out/parta --to out/submission
#
# The rules allow only the dataset itself in the upload (a .jsonl manifest and .wav audio);
# any other file is penalised. A run folder also holds excluded.jsonl, qa.jsonl, review.csv,
# TextGrids and the WAVs of held-back clips, so it must not be uploaded as it is. This step
# takes only what the manifest lists, checks it again in its new place, and counts the
# hours the way the rules do.
#
# - Several --run folders can be combined (team recordings, public clips); an id may appear once.
# - WAVs are hard-linked when possible (no extra disk space), otherwise copied.
# - Hours are the union of the source intervals of real recordings: a stretch of a source
#   file used twice counts once. The total must stay within the 200 h cap.
# - Two clips with identical audio are reported: the same recording under two ids would
#   inflate the dataset.
# - The summary is written next to the folder (<to>_summary.json), not inside it.
# - So is a copy of the manifest laid out for reading (<to>_readable.json). The manifest itself
#   must keep one record per line, which is what .jsonl means and what loaders expect, so its
#   lines are about 10,000 characters long. The readable copy holds the same records with a line
#   per field, per sentence and per word. It is for people; it is not uploaded.
import argparse
import hashlib
import json
import os
import shutil
import sys
from collections import defaultdict

from generator.validate import validate_manifest

MAX_HOURS = 200.0


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def source_entries(record):
    source = record["source"]
    return source if isinstance(source, list) else [source]


# Hours by the dataset rule: union of [start, end] per source file for real recordings;
# every synthetic file counts in full.
def unique_hours(records):
    intervals, synthetic_s = defaultdict(list), 0.0
    for record in records:
        for s in source_entries(record):
            if s.get("synthetic"):
                synthetic_s += s["end"] - s["start"]
            else:
                intervals[(s["corpus"], s["source_file"])].append((s["start"], s["end"]))
    real_s = 0.0
    for spans in intervals.values():
        spans.sort()
        current_start, current_end = spans[0]
        for start, end in spans[1:]:
            if start <= current_end:
                current_end = max(current_end, end)
            else:
                real_s += current_end - current_start
                current_start, current_end = start, end
        real_s += current_end - current_start
    return (real_s + synthetic_s) / 3600


# The records as one JSON array laid out for reading: a line per field, and a line per
# sentence, per word and per source piece. Parsing it gives back exactly the records.
def readable_text(records):
    one = lambda value: json.dumps(value, ensure_ascii=False)
    blocks = []
    for record in records:
        fields = []
        for key, value in record.items():
            if isinstance(value, list) and value:
                rows = ",\n".join("   " + one(row) for row in value)
                fields.append(f"  {one(key)}: [\n{rows}\n  ]")
            else:
                fields.append(f"  {one(key)}: {one(value)}")
        blocks.append(" {\n" + ",\n".join(fields) + "\n }")
    return "[\n" + ",\n".join(blocks) + "\n]\n"


def write_readable(records, path):
    text = readable_text(records)
    if json.loads(text) != list(records):
        raise ValueError("the readable copy does not hold the same records; not writing it")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return path


def _place(source, target):
    os.makedirs(os.path.dirname(target), exist_ok=True)
    try:
        os.link(source, target)
    except OSError:
        shutil.copyfile(source, target)


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def export(runs, to, replace=False, check_duplicates=True):
    if os.path.isdir(to) and os.listdir(to):
        leftovers = set(os.listdir(to)) - {"manifest.jsonl", "audio"}
        if not replace or leftovers:
            raise SystemExit(f"{to} is not empty" + (f" and holds other files {sorted(leftovers)}" if leftovers else "")
                             + "; choose an empty folder" + ("" if leftovers else " or pass --replace"))
        shutil.rmtree(to)
    os.makedirs(to, exist_ok=True)

    records, seen, problems = [], {}, []
    for run in runs:
        for record in read_jsonl(os.path.join(run, "manifest.jsonl")):
            if record["id"] in seen:
                problems.append(f"{record['id']} is in both {seen[record['id']]} and {run}")
                continue
            seen[record["id"]] = run
            wav = os.path.join(run, record["audio"])
            if not os.path.isfile(wav):
                problems.append(f"{record['id']}: {wav} is missing")
                continue
            _place(wav, os.path.join(to, record["audio"]))
            records.append(record)
    records.sort(key=lambda r: r["id"])
    with open(os.path.join(to, "manifest.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    validation = validate_manifest(os.path.join(to, "manifest.jsonl"))
    duplicates = []
    if check_duplicates:
        by_hash = defaultdict(list)
        for record in records:
            by_hash[_sha256(os.path.join(to, record["audio"]))].append(record["id"])
        duplicates = [ids for ids in by_hash.values() if len(ids) > 1]

    wavs = {os.path.join(root, name) for root, _, names in os.walk(os.path.join(to, "audio")) for name in names}
    listed = {os.path.join(to, r["audio"].replace("/", os.sep)) for r in records}
    stray = sorted(os.path.relpath(p, to) for p in wavs - listed)
    hours = unique_hours(records)
    summary = {
        "folder": to, "runs": list(runs), "records": len(records),
        "hours_by_rule": round(hours, 3), "hours_of_wav": round(sum(r["duration"] for r in records) / 3600, 3),
        "within_200h_cap": hours <= MAX_HOURS,
        "clips_with_speech": sum(1 for r in records if r["hi_words"]),
        "sentences": sum(len(r["sentences"]) for r in records), "words": sum(len(r["hi_words"]) for r in records),
        "speakers": len({r.get("speaker_id") for r in records if r.get("speaker_id")}),
        "records_without_speaker_id": sum(1 for r in records if not r.get("speaker_id")),
        "by_corpus_hours": {corpus: round(sum(r["duration"] for r in records if source_entries(r)[0]["corpus"] == corpus) / 3600, 3)
                            for corpus in sorted({source_entries(r)[0]["corpus"] for r in records})},
        "by_translation_method": {m: sum(1 for r in records if r["translation_method"] == m)
                                  for m in sorted({r["translation_method"] for r in records})},
        "validation_failing": validation["failing"], "validation_problems": dict(list(validation["problems"].items())[:20]),
        "identical_audio": duplicates, "files_not_in_manifest": stray, "problems": problems,
        "files_in_folder": sorted(os.listdir(to)),
    }
    with open(to.rstrip("/\\") + "_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    write_readable(records, to.rstrip("/\\") + "_readable.json")
    return summary


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m generator.export",
                                description="Build the folder that gets uploaded: manifest.jsonl and the WAVs it names, nothing else.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", nargs="+", default=["out/parta"], help="run folders holding manifest.jsonl and audio/")
    p.add_argument("--to", default="out/submission", help="the folder to upload (must be empty)")
    p.add_argument("--replace", action="store_true", help="rebuild a previous export in --to")
    p.add_argument("--no-duplicate-check", dest="check_duplicates", action="store_false",
                   help="skip hashing every WAV (the check for identical audio)")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    summary = export(args.run, args.to, args.replace, args.check_duplicates)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("validation_problems",)}, ensure_ascii=False, indent=1))
    ok = (not summary["validation_failing"] and not summary["identical_audio"] and not summary["files_not_in_manifest"]
          and not summary["problems"] and summary["within_200h_cap"])
    print("READY TO UPLOAD" if ok else "NOT READY: see the problems above")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
