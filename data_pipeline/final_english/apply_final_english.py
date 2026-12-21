# Apply the final English review to the merged Part A manifest.
#
#     python apply_final_english.py --manifest <merged/manifest.jsonl> --corrections corrections.jsonl
#         --out <manifest.jsonl> [--keep-before <copy of the input>] [--changes changes.csv]
#
# The input is the manifest stage 5 (../build_dataset) writes: the dataset as it was before this review.
# corrections.jsonl has one row per record the review touched:
#
#     {"record": "rec-000001", "kind": "retranslated", "en_text": {"0": "...", "2": "..."}}
#
# "en_text" gives the new English of the sentences that changed, by their position in the record's "sentences"
# (counted from 0). "kind" says what the record's translation_method becomes:
#     retranslated   the method is replaced by --retranslated-wording
#     corrected      "; " and --corrected-wording are added to the method the record already has
#
# Nothing else in a record is touched: not the Hindi, the word times, the sentence times, the ids, the speaker,
# the source or the audio path. Records without a row are written byte for byte. Every change goes to --changes
# with the old and the new text. --out may be the same file as --manifest; --keep-before then keeps the manifest
# as it was. The run stops, and writes nothing, if a row names a record or a sentence the manifest does not
# have, or if a new English line contains Devanagari.
#
# Run after stage 5 on the archived pipeline output, this reproduces the delivered manifest byte for byte;
# ../rebuild.py checks it.

import argparse
import csv
import json
import os
import re
import shutil

RETRANSLATED = ("earlier machine English read manually against the Hindi transcript; where a translation was wrong, "
                "the line was translated again with the help of Claude Sonnet 4.5, whole clip as context, "
                "one English line per Hindi sentence")
CORRECTED = "English then read manually against the Hindi transcript, and lines with errors corrected"
DEVANAGARI = re.compile(r"[ऀ-ॿ]")


def load_corrections(path):
    rows = {}
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row["kind"] not in ("retranslated", "corrected"):
                raise SystemExit(f"{path} line {n}: kind must be 'retranslated' or 'corrected'")
            if row["record"] in rows:
                raise SystemExit(f"{path} line {n}: {row['record']} is listed twice")
            rows[row["record"]] = row
    return rows


def apply(lines, corrections, retranslated_wording, corrected_wording):
    out, changes, seen = [], [], set()
    stats = {"records": 0, "records_touched": 0, "retranslated": 0, "corrected": 0,
             "sentences_changed": 0, "records_with_a_changed_sentence": 0, "methods_changed": 0}
    for line in lines:
        if not line.strip():
            continue
        record = json.loads(line)
        stats["records"] += 1
        row = corrections.get(record["id"])
        if row is None:
            out.append(line if line.endswith("\n") else line + "\n")
            continue
        seen.add(record["id"])
        stats["records_touched"] += 1
        stats[row["kind"]] += 1
        changed_here = 0
        for key, new in sorted(row["en_text"].items(), key=lambda kv: int(kv[0])):
            i = int(key)
            if not 0 <= i < len(record["sentences"]):
                raise SystemExit(f"{record['id']}: there is no sentence {i}")
            if not new.strip() or DEVANAGARI.search(new):
                raise SystemExit(f"{record['id']} sentence {i}: the new English is empty or contains Devanagari")
            old = record["sentences"][i]["en_text"]
            if new != old:
                changes.append([record["id"], i, old, new])
                record["sentences"][i]["en_text"] = new
                changed_here += 1
        stats["sentences_changed"] += changed_here
        stats["records_with_a_changed_sentence"] += changed_here > 0
        method = record["translation_method"]
        if row["kind"] == "retranslated":
            new_method = retranslated_wording
        else:
            new_method = method if method.endswith(corrected_wording) else method + "; " + corrected_wording
        stats["methods_changed"] += new_method != method
        record["translation_method"] = new_method
        out.append(json.dumps(record, ensure_ascii=False) + "\n")
    missing = sorted(set(corrections) - seen)
    if missing:
        raise SystemExit(f"{len(missing)} records of the corrections are not in the manifest, for example {missing[:3]}")
    return out, changes, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True, help="the merged manifest.jsonl of stage 5")
    ap.add_argument("--corrections", required=True, help="corrections.jsonl")
    ap.add_argument("--out", required=True, help="the final manifest to write (may be the same file as --manifest)")
    ap.add_argument("--keep-before", help="copy the input manifest here before anything is written")
    ap.add_argument("--changes", help="change log (default: changes.csv next to --keep-before, or next to --out)")
    ap.add_argument("--retranslated-wording", default=RETRANSLATED)
    ap.add_argument("--corrected-wording", default=CORRECTED)
    args = ap.parse_args()

    corrections = load_corrections(args.corrections)
    with open(args.manifest, encoding="utf-8", newline="") as f:
        lines = f.readlines()
    out, changes, stats = apply(lines, corrections, args.retranslated_wording, args.corrected_wording)

    if args.keep_before:
        os.makedirs(os.path.dirname(os.path.abspath(args.keep_before)), exist_ok=True)
        if os.path.abspath(args.keep_before) != os.path.abspath(args.manifest):
            shutil.copyfile(args.manifest, args.keep_before)
    changes_path = args.changes or os.path.join(os.path.dirname(os.path.abspath(args.keep_before or args.out)), "changes.csv")
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8", newline="") as f:
        f.writelines(out)
    with open(changes_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["record", "sentence", "old", "new"])
        writer.writerows(changes)
    print(json.dumps(stats, indent=1))
    print(f"written: {args.out}")
    print(f"change log: {changes_path}")


if __name__ == "__main__":
    main()
