# How much wording any two scripts share.
#
# validate.py already proves no sentence is reused.  That is not the same as
# no two scripts reading alike: two scripts drawn from one scenario keep its
# skeleton and differ only in the facts, so they can be word-for-word similar
# while sharing no whole sentence.  This measures that directly, over word
# five-grams, and prints the closest pairs.
#
#     python near_duplicates.py              # the twenty closest pairs
#     python near_duplicates.py --limit 60   # more of them
#     python near_duplicates.py --over 0.5   # every pair above a threshold
#
# The number reported is Jaccard overlap of five-gram sets: 1.0 is identical
# wording, 0.0 shares no five words in a row.  Scripts of one scenario sit
# higher than scripts of different scenarios by construction; what matters is
# that nothing approaches 1.0 and that the top of the list is not dominated by
# a handful of scenarios.

import argparse
import collections
import io
import json
import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
N = 5
# A five-gram this common is the scenario's own scaffolding, in so many
# scripts that pairing everything that shares it would cost more than it says.
COMMON = 120


def shingles(text):
    words = re.findall(r"\S+", text)
    if len(words) < N:
        return {tuple(words)} if words else set()
    return {tuple(words[i:i + N]) for i in range(len(words) - N + 1)}


def load(path):
    recs = []
    for line in io.open(path, encoding="utf-8"):
        r = json.loads(line)
        recs.append((r["id"], r["scenario"], shingles(r["hi_text"])))
    return recs


# Shared-shingle counts for every pair that shares anything worth note.
def pair_counts(recs):
    index = collections.defaultdict(list)
    for i, (_, _, sh) in enumerate(recs):
        for s in sh:
            index[s].append(i)
    shared = collections.Counter()
    for s, holders in index.items():
        if len(holders) < 2 or len(holders) > COMMON:
            continue
        for a in range(len(holders)):
            for b in range(a + 1, len(holders)):
                shared[(holders[a], holders[b])] += 1
    return shared


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=os.path.join(OUT, "scripts.jsonl"))
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--over", type=float, default=None,
                    help="print every pair at or above this overlap instead")
    args = ap.parse_args()

    recs = load(args.file)
    print(f"{len(recs)} scripts, {len(set(r[1] for r in recs))} scenarios")

    shared = pair_counts(recs)
    scored = []
    for (a, b), n in shared.items():
        sa, sb = recs[a][2], recs[b][2]
        union = len(sa) + len(sb) - n
        if union:
            scored.append((n / union, a, b))
    scored.sort(reverse=True)

    if args.over is not None:
        hits = [x for x in scored if x[0] >= args.over]
        print(f"{len(hits)} pairs at or above {args.over:.2f} overlap")
        rows = hits
    else:
        rows = scored[:args.limit]
        print(f"the {len(rows)} closest pairs:")

    for score, a, b in rows:
        ia, sca, _ = recs[a]
        ib, scb, _ = recs[b]
        same = "same scenario" if sca == scb else f"{sca} / {scb}"
        print(f"  {score:5.2f}  {ia}  {ib}  ({same})")

    if scored:
        same = [s for s, a, b in scored if recs[a][1] == recs[b][1]]
        diff = [s for s, a, b in scored if recs[a][1] != recs[b][1]]
        print()
        print(f"highest within one scenario : {max(same):.2f}" if same
              else "no two scripts of one scenario share five words in a row")
        print(f"highest across scenarios    : {max(diff):.2f}" if diff
              else "no two scripts of different scenarios overlap at all")
        worst = collections.Counter()
        for s, a, b in scored[:200]:
            worst[recs[a][1]] += 1
            worst[recs[b][1]] += 1
        print("scenarios most often in the closest two hundred pairs:")
        for sc, n in worst.most_common(8):
            print(f"  {sc}: {n}")


if __name__ == "__main__":
    main()
