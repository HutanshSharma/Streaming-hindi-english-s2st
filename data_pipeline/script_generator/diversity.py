# How varied is the corpus, measured rather than asserted.
#
#     python diversity.py

import collections
import io
import json
import os
import re
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
SPLIT = re.compile(r"[\s,।?!—;:.]+")


def words(t):
    return [w for w in SPLIT.split(t) if w]


def ngrams(toks, n):
    return [tuple(toks[i:i + n]) for i in range(len(toks) - n + 1)]


def main():
    recs = [json.loads(l) for l in
            io.open(os.path.join(OUT, "scripts.jsonl"), encoding="utf-8")]
    n = len(recs)

    sents = [s["hi"] for r in recs for s in r["sentences"]]
    toks = [w for s in sents for w in words(s)]

    print(f"scripts                   {n}")
    print(f"scenarios                 {len(set(r['scenario'] for r in recs))}"
          f"  ({min(collections.Counter(r['scenario'] for r in recs).values())}"
          f"-{max(collections.Counter(r['scenario'] for r in recs).values())}"
          f" scripts each)")
    print(f"sentences                 {len(sents)}  "
          f"({len(set(sents))} distinct, "
          f"{100.0 * len(set(sents)) / len(sents):.1f} %)")
    print(f"scripts, whole-text       {len(set(r['hi_text'] for r in recs))} distinct")
    print()

    print("WORDS (Hindi side)")
    print(f"  tokens                  {len(toks)}")
    print(f"  distinct word types     {len(set(toks))}")
    for k in (2, 3, 5):
        g = ngrams(toks, k)
        print(f"  distinct {k}-grams        {len(set(g))}  "
              f"({100.0 * len(set(g)) / len(g):.1f} % of all {k}-grams)")
    print()

    print("STRUCTURE")
    # A plan is which phrasing was used on which line. The same pattern in two
    # different scenarios is two different scripts, so the scenario has to be
    # part of the key -- counting shapes alone collapses them and understates
    # the variety badly.
    shapes = [(r["scenario"], tuple(tuple(x) for x in r["shape"]))
              for r in recs if "shape" in r]
    if shapes:
        counts = collections.Counter(shapes)
        shared = sum(c for c in counts.values() if c > 1)
        print(f"  distinct sentence plans {len(counts)} of {len(shapes)} scripts "
              f"({len(shapes) / len(counts):.2f} scripts per plan)")
        print(f"  scripts sharing a plan  {shared} "
              f"({100.0 * shared / len(shapes):.1f} %)")
        per = collections.defaultdict(set)
        for sc, sh in shapes:
            per[sc].add(sh)
        worst = min(per.items(), key=lambda kv: len(kv[1]))
        print(f"  per scenario            "
              f"{min(len(v) for v in per.values())}-"
              f"{max(len(v) for v in per.values())} distinct plans "
              f"(lowest: {worst[0]})")

    # How hard each pre-written sentence is being worked
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from generate import load_scenarios
    nvar = sum(len(l.variants) for sc in load_scenarios() for l in sc.lines)
    print(f"  pre-written phrasings   {nvar}, each used "
          f"{len(sents) / nvar:.1f} times on average")
    lens = collections.Counter(r["n_sentences"] for r in recs)
    print(f"  sentences per script    "
          f"{', '.join(f'{k}: {v}' for k, v in sorted(lens.items()))}")
    sl = [len(words(s)) for s in sents]
    print(f"  words per sentence      {min(sl)}-{max(sl)}, "
          f"mean {sum(sl) / len(sl):.1f}")
    print()

    print("OPENINGS AND ENDINGS")
    first = collections.Counter(r["sentences"][0]["hi"].split()[0].strip(",")
                                for r in recs)
    greet = sum(v for k, v in first.items()
                if k in ("हैलो", "नमस्ते", "राम", "नमस्कार", "हाँ", "जी"))
    print(f"  distinct opening words  {len(first)}")
    print(f"  open with a greeting    {100.0 * greet / n:.0f} %")
    print(f"  distinct first sentences {len(set(r['sentences'][0]['hi'] for r in recs))}")
    print(f"  distinct last sentences  {len(set(r['sentences'][-1]['hi'] for r in recs))}")
    print()

    print("FACTS IN THE TEXT (distinct values seen in the English side)")
    en = " ".join(r["en_text"] for r in recs)
    pats = {
        "person names": r"\b[A-Z][a-z]+ (?:[A-Z][a-z]+)\b",
        "rupee amounts": r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|"
                         r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|"
                         r"seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|"
                         r"sixty|seventy|eighty|ninety|hundred|thousand|lakh|crore)"
                         r"(?:[- ](?:\w+))*? (?:lakh|crore|thousand|hundred)\b",
        "dates": r"\bthe \w+ of (?:January|February|March|April|May|June|July|"
                 r"August|September|October|November|December)\b",
    }
    for label, p in pats.items():
        print(f"  {label:22s}  {len(set(re.findall(p, en)))} distinct")

    durs = [r["est_duration_sec"] for r in recs]
    print()
    print(f"DURATION                  {min(durs):.1f}-{max(durs):.1f} s, "
          f"mean {sum(durs) / len(durs):.1f} s, {sum(durs) / 3600:.1f} h total")


if __name__ == "__main__":
    main()
