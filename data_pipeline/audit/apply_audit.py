# Apply the manual translation audit to a Part A manifest.
#
#     python apply_audit.py --manifest <pipeline output.jsonl> --decisions decisions.json
#         --dataset indic_and_hiacc --out <audited.jsonl> [--changes changes.csv] [--review-log review_log.csv]
#
# The pipeline's manifest is the input; the audited manifest is written to --out. Two kinds of change:
# (a) automatic Devanagari repairs in hi_text and hi_words (legacy two-part vowel signs, a nukta typed after
#     the vowel sign, doubled signs): the word sequence stays the same, only the encoding of a word changes;
# (b) the reviewed decisions of decisions.json for this dataset: corrections of en_text, and of hi_text
#     punctuation (never a Hindi word; such an edit is rejected and counted).
# Every change goes to --changes (old and new text, what made it, and for an automatic repair why) and every
# reviewed sentence to --review-log with the decision taken, including "no change". Records that are not changed
# are written byte for byte. After every record hi_words must still be exactly the words of hi_text, or the run
# stops.
#
# The decisions were made by the team reading the Hindi against the English; the file records, per sentence,
# the decision and the corrected text. Run on the archived pipeline output and followed by stage 5
# (../build_dataset), this reproduces the delivered manifest byte for byte; ../rebuild.py checks it.

import argparse
import csv
import json
import os
import re

EDGE_PUNCT = "।॥,?!;:\"'()[]{}…–—.“”‘’/%"        # same as the pipeline's preprocessor/text.py
DEVANAGARI = re.compile(r"[ऀ-෿؀-ۿ]")
VOWEL_SIGNS = "".join(chr(c) for c in [0x93a, 0x93b] + list(range(0x93e, 0x94d)) + [0x94e, 0x94f, 0x955, 0x956, 0x957, 0x962, 0x963])


def tokens(line):
    return [w for w in (t.strip(EDGE_PUNCT) for t in line.split()) if w]


# Encoding repairs that do not change how a word is said.
def repair_devanagari(text):
    t = text
    t = t.replace("ाॅ", "ॉ")       # ा + ॅ  -> ॉ
    t = t.replace("ाे", "ो")       # ा + े  -> ो
    t = t.replace("ाै", "ौ")       # ा + ै  -> ौ
    t = re.sub("([%s])़" % VOWEL_SIGNS, "़\\1", t)          # vowel sign + nukta -> nukta + vowel sign
    t = re.sub("([%s])\\1+" % VOWEL_SIGNS, "\\1", t)                  # the same vowel sign typed twice
    t = re.sub("ं{2,}", "ं", t)                             # anusvara twice
    t = t.replace("ँं", "ँ").replace("ंँ", "ँ")   # candrabindu + anusvara
    return t


def apply(manifest, decisions, dataset, out_path, changes_path, log_path):
    by_key = {(d["dataset"], d["record"], int(d["sentence"])): d for d in decisions}
    changes, log = [], []
    stats = {"records": 0, "records_changed": 0, "en_edits": 0, "hi_punct_edits": 0, "devanagari_repairs": 0,
             "rejected": 0, "reviewed": 0, "no_change": 0}
    with open(manifest, encoding="utf-8", newline="") as f, \
            open(out_path, "w", encoding="utf-8", newline="") as out:
        for line in f:
            record = json.loads(line)
            stats["records"] += 1
            changed = False
            rid = record["id"]
            # (a) automatic Devanagari repairs, hi_text and hi_words together
            for i, s in enumerate(record["sentences"]):
                fixed = repair_devanagari(s["hi_text"])
                if fixed != s["hi_text"]:
                    changes.append([dataset, rid, i, "hi_text", "automatic Devanagari repair", s["hi_text"], fixed,
                                    "encoding of a word fixed (two-part vowel sign / nukta order / doubled sign)"])
                    s["hi_text"] = fixed
                    stats["devanagari_repairs"] += 1
                    changed = True
            for w in record.get("hi_words", []):
                fixed = repair_devanagari(w["w"])
                if fixed != w["w"]:
                    w["w"] = fixed
                    changed = True
            # (b) reviewed decisions
            for i, s in enumerate(record["sentences"]):
                d = by_key.get((dataset, rid, i))
                if d is None:
                    continue
                stats["reviewed"] += 1
                note = d.get("reason", "")
                applied = []
                new_en = (d.get("en_text_new") or "").strip()
                new_hi = (d.get("hi_text_new") or "").strip()
                if d["decision"] == "edit" and new_en and new_en != s["en_text"]:
                    if DEVANAGARI.search(new_en):
                        stats["rejected"] += 1
                        applied.append("English edit rejected (non-Latin script)")
                    else:
                        changes.append([dataset, rid, i, "en_text", "reviewed correction", s["en_text"], new_en, note])
                        s["en_text"] = new_en
                        stats["en_edits"] += 1
                        applied.append("English corrected")
                        changed = True
                if d["decision"] == "edit" and new_hi:
                    new_hi = repair_devanagari(new_hi)
                    if tokens(new_hi) != tokens(s["hi_text"]):
                        stats["rejected"] += 1
                        applied.append("Hindi edit rejected (words changed, only punctuation is allowed)")
                    elif new_hi != s["hi_text"]:
                        changes.append([dataset, rid, i, "hi_text", "reviewed punctuation fix", s["hi_text"], new_hi, note])
                        s["hi_text"] = new_hi
                        stats["hi_punct_edits"] += 1
                        applied.append("Hindi punctuation corrected")
                        changed = True
                if not applied:
                    stats["no_change"] += 1
                    applied.append("checked, no change needed")
                log.append([dataset, rid, i, d["decision"], "; ".join(applied), note])
            # the words with times must still be exactly the words of the transcript
            words = [w for s in record["sentences"] for w in tokens(s["hi_text"])]
            if record["sentences"] and words != [w["w"] for w in record["hi_words"]]:
                raise SystemExit("hi_words no longer match hi_text in %s" % rid)
            if changed:
                stats["records_changed"] += 1
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
            else:
                out.write(line)
    with open(changes_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["dataset", "record", "sentence", "field", "made_by", "old", "new", "reason"])
        writer.writerows(changes)
    with open(log_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["dataset", "record", "sentence", "decision", "result", "reason"])
        writer.writerows(log)
    return stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True, help="the pipeline's manifest.jsonl")
    ap.add_argument("--decisions", required=True, help="decisions.json")
    ap.add_argument("--dataset", default="indic_and_hiacc", help="which dataset's decisions apply")
    ap.add_argument("--out", required=True, help="the audited manifest to write")
    ap.add_argument("--changes", help="change log (default: <out folder>/changes.csv)")
    ap.add_argument("--review-log", help="review log (default: <out folder>/review_log.csv)")
    args = ap.parse_args()
    folder = os.path.dirname(os.path.abspath(args.out))
    os.makedirs(folder, exist_ok=True)
    decisions = json.load(open(args.decisions, encoding="utf-8"))
    stats = apply(args.manifest, decisions, args.dataset, args.out,
                  args.changes or os.path.join(folder, "changes.csv"),
                  args.review_log or os.path.join(folder, "review_log.csv"))
    print(json.dumps(stats, indent=1))
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
