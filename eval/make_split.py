"""Choose the held-out validation and test records for Part B.

Whole speakers are held out, so no voice in the two sets is heard in training.
Both sets are drawn with the same recipe from different speakers:

  * team recordings (scripted, every record carries numbers): about 100 records
  * IndicVoices (spontaneous speech): about 280 records
  * HiACC (code-switched speech): one speaker

Only records of at least 10 seconds are scored, because test sessions are
10 to 60 seconds long. Shorter records of a held-out speaker are still kept out
of training.

Output, under --out:
    validation.txt, test.txt   record ids that are scored
    held_out.txt               every record of every held-out speaker (give this to
                               build_pairs.py --exclude)
    split_summary.json         what each set contains

usage:
    python make_split.py --manifest manifest.jsonl --out .
"""
import argparse
import collections
import json
import os
import random
import re

NUMBER = re.compile(r"\b(zero|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|lakhs?|crores?|rupees?)\b", re.I)
LAKH = re.compile(r"\b(lakh|crore)", re.I)
NEGATION = re.compile(r"(नहीं|नही|(^|\s)मत(\s|$)|(^|\s)ना?(\s|[,।?]|$))")
MONTH = re.compile(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\b")
MIN_SECONDS = 10.0


def origin(rec):
    src = rec["source"]
    corpus = (src[0] if isinstance(src, list) else src)["corpus"]
    if corpus.startswith("team"):
        return "team"
    return "indicvoices" if corpus.startswith("IndicVoices") else "hiacc"


def has_name(text):
    words = text.split()[1:]
    return any(re.match(r"[A-Z][a-z]", w) for w in words)


def pick(speakers, target, rng, low, high, taken):
    """Take whole speakers in random order until `target` scored records are reached."""
    names = sorted(s for s, recs in speakers.items() if low <= len(recs) <= high and s not in taken)
    rng.shuffle(names)
    chosen, scored = [], 0
    for s in names:
        if scored >= target:
            break
        n = sum(1 for r in speakers[s] if r["duration"] >= MIN_SECONDS)
        if n == 0:
            continue
        chosen.append(s)
        scored += n
    taken.update(chosen)
    return chosen


def describe(recs):
    sent = [s for r in recs for s in r["sentences"]]
    dur = [r["duration"] for r in recs]
    return {
        "records": len(recs),
        "hours": round(sum(dur) / 3600, 2),
        "sentences": len(sent),
        "speakers": len({(origin(r), r.get("speaker_id")) for r in recs}),
        "by_source": dict(collections.Counter(origin(r) for r in recs)),
        "by_length": {
            "10-20 s": sum(1 for d in dur if d < 20),
            "20-40 s": sum(1 for d in dur if 20 <= d < 40),
            "40-60 s": sum(1 for d in dur if d >= 40),
        },
        "sentences_with_a_number": sum(1 for s in sent if NUMBER.search(s["en_text"])),
        "sentences_with_lakh_or_crore": sum(1 for s in sent if LAKH.search(s["en_text"])),
        "sentences_with_a_month": sum(1 for s in sent if MONTH.search(s["en_text"])),
        "sentences_with_a_name": sum(1 for s in sent if has_name(s["en_text"])),
        "sentences_with_a_negation": sum(1 for s in sent if NEGATION.search(s["hi_text"])),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--team", type=int, default=100, help="team records scored per set")
    p.add_argument("--indicvoices", type=int, default=280, help="IndicVoices records scored per set")
    p.add_argument("--hiacc", type=int, default=10, help="HiACC records scored per set")
    a = p.parse_args()

    by = {"team": collections.defaultdict(list), "indicvoices": collections.defaultdict(list), "hiacc": collections.defaultdict(list)}
    with open(a.manifest, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            by[origin(rec)][rec.get("speaker_id")].append(rec)

    rng = random.Random(a.seed)
    taken = {"team": set(), "indicvoices": set(), "hiacc": set()}
    sets = {}
    for name in ("validation", "test"):
        chosen = {
            "team": pick(by["team"], a.team, rng, 20, 60, taken["team"]),
            "indicvoices": pick(by["indicvoices"], a.indicvoices, rng, 3, 20, taken["indicvoices"]),
            "hiacc": pick(by["hiacc"], a.hiacc, rng, 8, 23, taken["hiacc"]),
        }
        all_recs = [r for g, spk in chosen.items() for s in spk for r in by[g][s]]
        sets[name] = {
            "speakers": chosen,
            "scored": sorted((r for r in all_recs if r["duration"] >= MIN_SECONDS), key=lambda r: r["id"]),
            "all": all_recs,
        }

    os.makedirs(a.out, exist_ok=True)
    held = sorted(r["id"] for s in sets.values() for r in s["all"])
    assert len(held) == len(set(held))
    for name, s in sets.items():
        with open(os.path.join(a.out, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(r["id"] for r in s["scored"]) + "\n")
    with open(os.path.join(a.out, "held_out.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(held) + "\n")

    total = sum(len(recs) for g in by.values() for recs in g.values())
    summary = {
        "seed": a.seed,
        "records_in_dataset": total,
        "records_held_out": len(held),
        "records_left_for_training": total - len(held),
        "validation": dict(describe(sets["validation"]["scored"]), held_out_speakers=sets["validation"]["speakers"]),
        "test": dict(describe(sets["test"]["scored"]), held_out_speakers=sets["test"]["speakers"]),
    }
    with open(os.path.join(a.out, "split_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
