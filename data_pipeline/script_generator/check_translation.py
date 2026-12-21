# Check that each pre-written sentence says the same thing in all three forms.
#
# The three versions are authored together, so they cannot drift apart silently —
# but a clause can still be dropped or a negation lost in the writing. This looks
# for the mismatches that matter and prints them for a human to read.
#
#     python check_translation.py            # the templates in packs/
#     python check_translation.py --corpus   # the generated sentences as well

import argparse
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate import load_scenarios

HI_NEG = re.compile(r"(?:^|\s)(नहीं|मत|बिना)(?:\s|,|।|\?|$)")
# "न ... न ..." is a real negation; "कोई न कोई" (somebody or other) is not
HI_NA_NA = re.compile(r"(?<!कोई )(?:^|\s)न\s")
EN_NEG = re.compile(r"\b(not|no|never|nor|neither|without|cannot|n't|nothing|"
                    r"nobody|none|refuse[ds]?|unpaid)\b", re.I)

# a speaker taking a figure back, not merely any "no"
HI_FIX = re.compile(r"(सॉरी|नहीं नहीं|अरे नहीं|अरे सॉरी)")
EN_FIX = re.compile(r"(\bsorry\b|—\s*no\b|\bno,)", re.I)

# No condition check: Hindi "तो" is both "then" and a bare emphatic particle
# ("{charge} तो मैंने दे ही दिया था"), so it cannot be told apart by rule, and
# flagging it buries the real mismatches in false alarms.


def words(text):
    return [w for w in re.split(r"[\s,।?!—;:]+", text) if w]


# Everything questionable about one sentence, as short labels.
def problems_for(hi, rom, en):
    out = []

    if hi.rstrip().endswith("?") != en.rstrip().endswith("?"):
        out.append("question mark on one side only")

    hi_neg = bool(HI_NEG.search(hi) or HI_NA_NA.search(hi))
    if hi_neg != bool(EN_NEG.search(en)):
        out.append("negation on one side only")

    if bool(HI_FIX.search(hi)) != bool(EN_FIX.search(en)):
        out.append("self-correction on one side only")

    # A clause dropped in translation shows up as a big length gap.  Hindi and
    # English run close in word count here because both spell numbers out.
    h, e = len(words(hi)), len(words(en))
    if h and e:
        ratio = e / h
        if ratio < 0.55 or ratio > 1.85:
            out.append(f"length gap (hi {h} words, en {e})")

    # The Hinglish is the Hindi in Latin letters, so it should track its length.
    r = len(words(rom))
    if h and abs(r - h) > max(4, 0.5 * h):
        out.append(f"Hinglish length gap (hi {h}, rom {r})")

    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", action="store_true",
                    help="also check every generated sentence")
    ap.add_argument("--show", type=int, default=40)
    args = ap.parse_args()

    flagged = []
    n = 0
    for sc in load_scenarios():
        for li, line in enumerate(sc.lines):
            for vi, v in enumerate(line.variants):
                n += 1
                for p in problems_for(v.hi, v.rom, v.en):
                    flagged.append((f"{sc.id}|{li}|{vi}", p, v.hi, v.en))

    print(f"templates checked   {n}")
    print(f"templates flagged   {len(set(f[0] for f in flagged))}")
    by_kind = {}
    for _, p, _, _ in flagged:
        key = p.split(" (")[0]
        by_kind[key] = by_kind.get(key, 0) + 1
    for k, c in sorted(by_kind.items(), key=lambda x: -x[1]):
        print(f"  {c:4d}  {k}")
    print()
    for where, p, hi, en in flagged[:args.show]:
        print(f"[{p}] {where}")
        print(f"   HI {hi}")
        print(f"   EN {en}")

    if args.corpus:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "out", "scripts.jsonl")
        bad = 0
        total = 0
        for line in io.open(path, encoding="utf-8"):
            r = json.loads(line)
            for s in r["sentences"]:
                total += 1
                if problems_for(s["hi"], s["rom"], s["en"]):
                    bad += 1
        print()
        print(f"corpus sentences    {total}")
        print(f"corpus flagged      {bad}")


if __name__ == "__main__":
    main()
