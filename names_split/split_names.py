"""Step 2 of the name split: share of name words found, by kind (person, place, organisation, product,
other), in the speech and in the text stream, for the base, supervised set A and the final model.

    python names_split/split_names.py [--dir names_split]

Reads occurrences.jsonl (from extract_names.py) and labels.py. Writes names_split.json (the figures of
Tables 5 and 6 of the report) and name_labels.tsv (every name word with its kind and result).
"""
import argparse
import collections
import json
import os
import random

from labels import table

MODELS = ("base", "supA", "final")
KINDS = ("person", "place", "organisation", "product or brand", "other")


def rate(rows, key):
    return 100 * sum(r[key] for r in rows) / len(rows)


def range95(rows, key, rounds=1000, seed=0):
    """95 % range by resampling records, as score.py does."""
    by = collections.defaultdict(list)
    for r in rows:
        by[r["id"]].append(r)
    ids = list(by)
    rng = random.Random(seed)
    vals = sorted(rate([x for i in (rng.choice(ids) for _ in ids) for x in by[i]] or rows, key) for _ in range(rounds))
    return round(vals[int(0.025 * rounds)], 2), round(vals[int(0.975 * rounds) - 1], 2)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    occ = [json.loads(l) for l in open(os.path.join(a.dir, "occurrences.jsonl"), encoding="utf-8")]
    lab = table()
    phrases = {o["phrase"] for o in occ}
    assert not set(lab) - phrases, set(lab) - phrases
    for o in occ:
        o["kind"] = lab.get(o["phrase"], "person")   # every phrase not listed in labels.py is a person

    out = {}
    print(f"{'kind':18} {'n':>4} | speech: base  supA  final (95% final) | text: base  supA  final | missed (speech) base/final")
    for k in KINDS + ("all names",):
        rows = occ if k == "all names" else [o for o in occ if o["kind"] == k]
        rng = range95(rows, "speech_final")
        miss = {m: sum(not r[f"speech_{m}"] for r in rows) for m in MODELS}
        by_src = collections.Counter(r["source"] for r in rows if not r["speech_final"])
        out[k] = {"n": len(rows),
                  "speech": {m: round(rate(rows, f"speech_{m}"), 2) for m in MODELS},
                  "speech_final_range95": rng,
                  "text": {m: round(rate(rows, f"text_{m}"), 2) for m in MODELS},
                  "missed_speech": miss,
                  "final_missed_by_source": dict(by_src)}
        sp, tx = out[k]["speech"], out[k]["text"]
        print(f"{k:18} {len(rows):4} | {sp['base']:6.2f} {sp['supA']:6.2f} {sp['final']:6.2f} {rng} | "
              f"{tx['base']:6.2f} {tx['supA']:6.2f} {tx['final']:6.2f} | {miss['base']}/{miss['final']}")

    with open(os.path.join(a.dir, "names_split.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(a.dir, "name_labels.tsv"), "w", encoding="utf-8") as f:
        f.write("record_id\tsource\tword\tphrase\tkind\tspeech_base\tspeech_final\ttext_base\ttext_final\n")
        for o in occ:
            f.write(f"{o['id']}\t{o['source']}\t{o['word']}\t{o['phrase']}\t{o['kind']}\t{int(o['speech_base'])}\t"
                    f"{int(o['speech_final'])}\t{int(o['text_base'])}\t{int(o['text_final'])}\n")


if __name__ == "__main__":
    main()
