# Declare the review on the records whose English was corrected after the machine translation.
#
#     python stamp_translation_method.py --manifest <audited manifest.jsonl> --decisions <audit/decisions.json>
#         --out <stamped.jsonl> [--dataset indic_and_hiacc] [--wording "reviewed and corrected manually"]
#
# The machine translator wrote translation_method ending in "; not reviewed". For every record with an English
# correction in the audit's decisions, this removes that ending and appends "; <wording>". Records whose only
# change was Hindi punctuation or encoding keep their translation_method, since the translation itself was not
# touched. It runs on the audited manifest, before the merge, while the records still carry the ids the
# decisions name. Nothing else in any record changes; untouched records are copied byte for byte.

import argparse
import io
import json


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--decisions", required=True, help="decisions.json of the audit")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dataset", default="indic_and_hiacc", help="which dataset's decisions apply")
    ap.add_argument("--wording", default="reviewed and corrected manually")
    args = ap.parse_args()

    decisions = json.load(io.open(args.decisions, encoding="utf-8"))
    changed = {d["record"] for d in decisions
               if d["dataset"] == args.dataset and d["decision"] == "edit" and (d.get("en_text_new") or "").strip()}
    stamped = already = 0
    seen = set()
    with io.open(args.out, "w", encoding="utf-8", newline="\n") as out:
        for line in io.open(args.manifest, encoding="utf-8"):
            if not line.strip():
                continue
            rec = json.loads(line)
            seen.add(rec["id"])
            if rec["id"] in changed and args.wording not in rec["translation_method"]:
                method = rec["translation_method"].replace("; not reviewed", "")
                rec["translation_method"] = method + "; " + args.wording
                out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                stamped += 1
            else:
                already += rec["id"] in changed
                out.write(line if line.endswith("\n") else line + "\n")
    print(f"records with English corrected: {len(changed)}; stamped now: {stamped}; already stamped: {already}; "
          f"listed but not in this manifest: {len(changed - seen)}")
    print(f"written: {args.out}")


if __name__ == "__main__":
    main()
