"""How dense each source of the dataset is in what the evaluation grades.

Counts, per source, the share of English reference sentences that hold a name, a number, an amount, a digit
string, a negation, or the words lakh / crore, using the entity rules of eval/score.py.

usage:  python entity_density.py <code folder> <manifest.jsonl>
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.join(sys.argv[1], "eval"))
import score as S  # noqa: E402

tot = collections.defaultdict(collections.Counter)
with open(sys.argv[2], encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        r = json.loads(line)
        c = tot[S.origin(r)]
        c["records"] += 1
        for s in r["sentences"]:
            c["sentences"] += 1
            _, ents, neg = S.analyse(s["en_text"])
            for k in {k for k, _ in ents}:
                c["with " + k] += 1
            c["with name"] += 1 if S.reference_names(s["en_text"]) else 0
            c["with negation"] += 1 if neg else 0
            t = s["en_text"].lower()
            c["with lakh or crore"] += 1 if ("lakh" in t or "crore" in t) else 0
for source, c in sorted(tot.items()):
    n = c["sentences"]
    print("%s: %d records, %d sentences" % (source, c["records"], n))
    for k in sorted(c):
        if k.startswith("with "):
            print("   sentences %-22s %6d  %5.1f %%" % (k, c[k], 100.0 * c[k] / n))
