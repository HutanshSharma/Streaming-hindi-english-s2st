# Check the generated corpus against the rules it has to meet.
#
#     python validate.py
#
# Fails loudly on anything that would break the Part A transcript conventions
# (IndicVoices Level 1), the clip-length limit, or the uniqueness requirement.

import collections
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import estimate_duration, syllables

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")

DEVANAGARI = re.compile(r"[ऀ-ॿ]")

# Some scripts leave a code as a figure in the Hindi and let the Hinglish say
# how to read it, so a digit there is not by itself a fault -- but a figure the
# Hinglish never reads out is, because the speaker is then left guessing
# whether to say it in Hindi or in English.
EN_WORD = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
           "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine"}
SENT_END = ("।", "?", "!")

# How fast a reader might actually be, either side of the model's 5.5.
SLOW, FAST = 4.7, 6.3


def main():
    path = os.path.join(OUT, "scripts.jsonl")
    records = [json.loads(l) for l in io.open(path, encoding="utf-8")]
    problems = collections.Counter()
    examples = {}

    def bad(kind, detail):
        problems[kind] += 1
        examples.setdefault(kind, detail)

    ids, scripts = set(), set()
    durs, slow_durs, fast_durs = [], [], []
    sent_counter = collections.Counter()
    by_scenario = collections.Counter()
    tag_counter = collections.Counter()

    for r in records:
        if r["id"] in ids:
            bad("duplicate id", r["id"])
        ids.add(r["id"])
        by_scenario[r["scenario"]] += 1
        tag_counter.update(r["tags"])

        if r["hi_text"] in scripts:
            bad("duplicate script", r["id"])
        scripts.add(r["hi_text"])

        sents = r["sentences"]
        if len(sents) != r["n_sentences"]:
            bad("sentence count mismatch", r["id"])

        hi_all = [s["hi"] for s in sents]
        sent_counter.update(hi_all)

        for s in sents:
            hi, rom, en = s["hi"], s["rom"], s["en"]
            if not hi.strip() or not rom.strip() or not en.strip():
                bad("empty side", r["id"])
            if re.search(r"[0-9]", hi):
                spoken = set(re.findall(r"[a-z]+", rom.lower()))
                unread = sorted({EN_WORD[d] for d in re.findall(r"[0-9]", hi)
                                 if EN_WORD[d] not in spoken})
                if unread:
                    bad("figure in Hindi the Hinglish never reads out "
                        f"({', '.join(unread)})", hi)
            if re.search(r"[0-9]", rom):
                bad("digit in Hinglish", rom)
            if not hi.rstrip().endswith(SENT_END):
                bad("Hindi sentence not ended with danda", hi)
            if DEVANAGARI.search(rom):
                bad("Devanagari in Hinglish", rom)
            if DEVANAGARI.search(en):
                bad("Devanagari in English", en)
            if "{" in hi or "{" in rom or "{" in en:
                bad("unfilled slot", hi)
            if re.search(r"\s{2,}", hi):
                bad("double space in Hindi", hi)

        d = estimate_duration(hi_all)
        durs.append(d)
        slow_durs.append(estimate_duration(hi_all, rate=SLOW))
        fast_durs.append(estimate_duration(hi_all, rate=FAST))
        if abs(d - r["est_duration_sec"]) > 0.05:
            bad("duration does not match record", r["id"])

    over_60 = sum(1 for d in slow_durs if d > 60)
    under_10 = sum(1 for d in fast_durs if d < 10)

    print(f"records                 {len(records)}")
    print(f"unique ids              {len(ids)}")
    print(f"unique scripts          {len(scripts)}")
    print(f"scenarios               {len(by_scenario)} "
          f"({min(by_scenario.values())}-{max(by_scenario.values())} each)")
    print(f"sentences               {sum(sent_counter.values())} "
          f"({len(sent_counter)} distinct)")
    top = sent_counter.most_common(1)[0]
    print(f"most repeated sentence  {top[1]} times")
    if top[1] > 1:
        repeats = sum(c - 1 for c in sent_counter.values() if c > 1)
        bad("repeated sentence", f"{top[0][:60]} ({top[1]} times, "
                                 f"{repeats} duplicate instances)")
    print(f"estimated at 5.5 syl/s  {min(durs):.1f}-{max(durs):.1f} s, "
          f"mean {sum(durs) / len(durs):.1f} s")
    print(f"  a slow reader (4.7)   {min(slow_durs):.1f}-{max(slow_durs):.1f} s, "
          f"{over_60} over the 60 s clip limit")
    print(f"  a fast reader (6.3)   {min(fast_durs):.1f}-{max(fast_durs):.1f} s, "
          f"{under_10} under the 10 s minimum")
    print(f"total estimated audio   {sum(durs) / 3600:.1f} h")
    print()
    print("content coverage (scripts carrying each element):")
    for tag in ("self-correction", "negation", "condition", "amounts",
                "digits", "dates", "times"):
        n = tag_counter.get(tag, 0)
        print(f"  {tag:18s} {n:5d}  {100.0 * n / len(records):5.1f} %")

    print()
    if problems:
        print("PROBLEMS")
        for kind, count in problems.most_common():
            print(f"  {count:5d}  {kind}  e.g. {examples[kind][:80]}")
        raise SystemExit(1)
    print("no problems found")


if __name__ == "__main__":
    main()
