# Generate the speaker-script corpus.
#
#     python generate.py --total 3600
#
# Writes, under out/:
#     scripts.jsonl          one record per script, all three versions
#     scripts_hi.txt         Devanagari only, in script order
#     scripts_rom.txt        Hinglish only, same order
#     scripts_en.txt         English only, same order
#     index.csv              id, scenario, tags, sentence count, estimated seconds
#     sheets/sheet_NNN.md    recording sheets, 20 scripts each, three versions side by side
#
# The run is deterministic: the same code produces the same corpus byte for byte.

import argparse
import collections
import csv
import importlib
import io
import json
import os
import pkgutil
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import engine
from engine import Collision, check_scenario, render_script, script_seed

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


# Every scenario in packs/, in a fixed order.
def load_scenarios():
    import packs
    found = []
    for mod in sorted(m.name for m in pkgutil.iter_modules(packs.__path__)):
        m = importlib.import_module(f"packs.{mod}")
        found.extend(getattr(m, "SCENARIOS", []))
    ids = [s.id for s in found]
    dupes = [i for i, c in collections.Counter(ids).items() if c > 1]
    if dupes:
        raise SystemExit(f"duplicate scenario ids: {dupes}")
    return found


# Spread `total` scripts over `n` scenarios as evenly as possible.
def allocate(total, n):
    base, extra = divmod(total, n)
    return [base + (1 if i < extra else 0) for i in range(n)]


# Required lines that cannot produce as many distinct sentences as needed.
#
# Returns (short, tight).  A *short* line cannot even cover its scenario's
# share, so that scenario is bound to fall short and the others have to make
# it up -- that is worth stopping for.  A *tight* line clears the share but
# has little room above it; the generator can usually still place it by
# picking different optional lines around it, so that is only a note.
def check_supply(scenarios, quota, draws=400):
    from engine import _contexts
    short, tight = [], []
    for sc, want in zip(scenarios, quota):
        ctxs = [_contexts(sc.build(random.Random(k)))[0] for k in range(draws)]
        for li, line in enumerate(sc.lines):
            if line.optional:
                continue
            forms = set()
            for v in line.variants:
                forms |= {v.hi.format(**c) for c in ctxs}
            if len(forms) < want:
                short.append(f"{sc.id} line {li}: {len(forms)} possible "
                             f"sentences for {want} scripts")
            elif len(forms) < want * 1.5:
                tight.append(f"{sc.id} line {li}: {len(forms)} possible "
                             f"sentences for {want} scripts")
    return short, tight


SHINGLE = 5


# How many ways this scenario can open, counting greetings drawn.
def _openings(sc):
    from slots import GREETINGS
    return sum(len(GREETINGS) if "{greet}" in v.hi else 1
               for v in sc.lines[0].variants)


# Word five-grams, for telling how much two scripts read alike.
def _shingles(text):
    w = text.split()
    if len(w) < SHINGLE:
        return {tuple(w)}
    return {tuple(w[i:i + SHINGLE]) for i in range(len(w) - SHINGLE + 1)}


def _overlap(a, b):
    both = len(a & b)
    return both / (len(a) + len(b) - both) if both else 0.0


# Keeps the scripts of one scenario from reading like each other.
#
# No sentence recurs anywhere in the corpus, but that alone does not stop
# two scripts of one scenario from opening on the same phrasing, keeping the
# same sentences and differing only in the facts.  This holds three things
# apart: which opener was used, which lines were kept with which phrasing,
# and how much wording two scripts share outright.
#
# The checks are tried hardest first and then eased, so a scenario with
# little to draw on still fills its share rather than coming up short.
class Spread:
    def __init__(self, want, max_overlap, openings):
        self.want = want
        self.max_overlap = max_overlap
        self.openings = max(1, openings)
        self.openers = collections.Counter()
        self.shapes = set()
        self.shingles = []

    # The most scripts of one scenario that may open the same way.
    #
    # It is the scenario's own openings that set this: four openers, two or
    # three of which draw a greeting from a pool of ten, usually comes to
    # twenty-two ways in, and a scenario of eight to fourteen scripts can
    # then be asked to open differently every time.  A scenario with fewer
    # ways in is asked for less, so the check does not thrash on something
    # it cannot have.  It counts the script being considered and grows with
    # the scenario, so one that takes on another's share stays as spread.
    @property
    def opener_cap(self):
        used = max(self.want, len(self.shingles) + 1)
        return max(1, -(-used // self.openings))

    # How the script opens: which opener, and which greeting it drew.
    #
    # Keyed on the phrasing, not on the rendered words -- two scripts that
    # open on the same sentence with a different name in it are the same
    # opening, and that is the repetition worth spreading out.
    @staticmethod
    def _opening(rec):
        return rec["opening"]

    # How much easing this draw needs: 0 is the strictest it can be.
    def tier(self, rec):
        shape = tuple(tuple(p) for p in rec["shape"])
        opener = self._opening(rec)
        sh = _shingles(" ".join(s["hi"] for s in rec["sentences"]))
        worst = max((_overlap(sh, prev) for prev in self.shingles), default=0.0)

        if (shape not in self.shapes and self.openers[opener] < self.opener_cap
                and worst <= self.max_overlap):
            return 0
        if (self.openers[opener] <= self.opener_cap
                and worst <= self.max_overlap + 0.08):
            return 1
        if worst <= self.max_overlap + 0.15:
            return 2
        return 3

    def keep(self, rec):
        self.shapes.add(tuple(tuple(p) for p in rec["shape"]))
        self.openers[self._opening(rec)] += 1
        self.shingles.append(
            _shingles(" ".join(s["hi"] for s in rec["sentences"])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--total", type=int, default=3600)
    ap.add_argument("--min-sec", type=float, default=42.0)
    ap.add_argument("--max-sec", type=float, default=53.0)
    ap.add_argument("--max-repeat", type=int, default=20,
                    help="how often one sentence may recur in the whole corpus")
    ap.add_argument("--max-overlap", type=float, default=0.20,
                    help="how much wording two scripts of one scenario may "
                         "share, as five-gram overlap; eased when a scenario "
                         "cannot fill its share under it")
    ap.add_argument("--rate", type=float, default=None,
                    help="syllables per second; raise it once real recordings "
                         "are timed")
    args = ap.parse_args()

    if args.rate:
        engine.SYLLABLES_PER_SECOND = args.rate

    scenarios = load_scenarios()
    if not scenarios:
        raise SystemExit("no scenarios found in packs/")

    errors, warnings = [], []
    for sc in scenarios:
        e, w = check_scenario(sc)
        errors += e
        warnings += w
    if errors:
        for e in errors[:40]:
            print("ERROR", e)
        raise SystemExit(f"{len(errors)} template errors; nothing generated")
    for w in warnings[:10]:
        print("note:", w)

    quota = allocate(args.total, len(scenarios))

    # A required sentence has to be able to come out differently as many times
    # as the scenario is used, or the scenario quietly falls short of its share
    # and the other scenarios are over-represented to make up for it.
    short, tight = check_supply(scenarios, quota)
    if short:
        print(f"note: {len(short)} required lines cannot cover their "
              f"scenario's whole share, e.g. {short[0]}")
        print("      those scenarios fall short and the rest make it up; "
              "the shortfall list below says by how much")
    if tight:
        print(f"note: {len(tight)} required lines have little room above "
              f"their share, e.g. {tight[0]}")
    seen_sentences = collections.Counter()
    seen_scripts = set()
    records = []
    failures = []

    spread = {sc.id: Spread(want, args.max_overlap, _openings(sc))
              for sc, want in zip(scenarios, quota)}
    eased = collections.Counter()

    for sc, want in zip(scenarios, quota):
        made = 0
        index = 0
        while made < want and index < want * 40:
            ok = False
            # Most draws never get this far -- they fall outside the duration
            # window or would repeat a sentence -- so the easing counts the
            # candidates the spread check actually saw, not the seeds tried.
            # Counting seeds let a scenario whose draws mostly fail slip
            # straight to the loosest check without one strict draw.
            candidates = 0
            for attempt in range(90):
                rng = random.Random(script_seed(sc.id, index, attempt))
                try:
                    rec, key, hi_sents = render_script(
                        sc, rng, seen_sentences, seen_scripts,
                        target=(args.min_sec, args.max_sec),
                        max_repeat=args.max_repeat)
                except Collision:
                    continue
                # Hold out for a script that reads unlike the ones this
                # scenario already has, and settle for less only after the
                # strict draws have been given a fair run.
                candidates += 1
                tier = spread[sc.id].tier(rec)
                if tier > candidates // 8:
                    continue
                eased[tier] += 1
                spread[sc.id].keep(rec)
                seen_scripts.add(key)
                seen_sentences.update(hi_sents)
                records.append(rec)
                made += 1
                ok = True
                break
            index += 1
            if not ok and index > want * 20:
                break
        if made < want:
            failures.append((sc.id, made, want))

    # Any scenario that could not fill its share is made up by the others.
    next_index = {sc.id: want * 40 for sc, want in zip(scenarios, quota)}
    while len(records) < args.total:
        added = 0
        for sc in scenarios:
            if len(records) >= args.total:
                break
            idx = next_index[sc.id]
            candidates = 0
            for attempt in range(90):
                rng = random.Random(script_seed(sc.id, idx, attempt))
                try:
                    rec, key, hi_sents = render_script(
                        sc, rng, seen_sentences, seen_scripts,
                        target=(args.min_sec, args.max_sec),
                        max_repeat=args.max_repeat)
                except Collision:
                    continue
                candidates += 1
                tier = spread[sc.id].tier(rec)
                if tier > candidates // 8:
                    continue
                eased[tier] += 1
                spread[sc.id].keep(rec)
                seen_scripts.add(key)
                seen_sentences.update(hi_sents)
                records.append(rec)
                added += 1
                break
            next_index[sc.id] = idx + 1
        if added == 0:
            break

    records.sort(key=lambda r: r["scenario"])
    for i, rec in enumerate(records, 1):
        rec["id"] = f"hp-{i:04d}"

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(OUT, "sheets"), exist_ok=True)
    write_outputs(records)
    report(records, seen_sentences, failures, args, eased)


def write_outputs(records):
    with io.open(os.path.join(OUT, "scripts.jsonl"), "w",
                 encoding="utf-8", newline="\n") as f:
        for r in records:
            ordered = {
                "id": r["id"], "scenario": r["scenario"], "title": r["title"],
                "tags": r["tags"], "n_sentences": r["n_sentences"],
                "est_duration_sec": r["est_duration_sec"],
                "shape": r["shape"],
                "hi_text": " ".join(s["hi"] for s in r["sentences"]),
                "rom_text": " ".join(s["rom"] for s in r["sentences"]),
                "en_text": " ".join(s["en"] for s in r["sentences"]),
                "sentences": r["sentences"],
            }
            f.write(json.dumps(ordered, ensure_ascii=False) + "\n")

    for field, fname in (("hi", "scripts_hi.txt"), ("rom", "scripts_rom.txt"),
                         ("en", "scripts_en.txt")):
        with io.open(os.path.join(OUT, fname), "w",
                     encoding="utf-8", newline="\n") as f:
            for r in records:
                f.write(f"### {r['id']}  |  {r['title']}  |  "
                        f"~{r['est_duration_sec']:.0f} s\n")
                for s in r["sentences"]:
                    f.write(s[field] + "\n")
                f.write("\n")

    with io.open(os.path.join(OUT, "index.csv"), "w",
                 encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "scenario", "title", "tags", "n_sentences",
                    "est_duration_sec", "speaker_code", "recorded_on"])
        for r in records:
            w.writerow([r["id"], r["scenario"], r["title"], " ".join(r["tags"]),
                        r["n_sentences"], f"{r['est_duration_sec']:.1f}", "", ""])

    per_sheet = 20
    for start in range(0, len(records), per_sheet):
        chunk = records[start:start + per_sheet]
        n = start // per_sheet + 1
        path = os.path.join(OUT, "sheets", f"sheet_{n:03d}.md")
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(f"# Recording sheet {n:03d}\n\n")
            f.write(f"Scripts {chunk[0]['id']} to {chunk[-1]['id']}. "
                    f"Read the Devanagari or the Hinglish, whichever you read "
                    f"faster — they are the same words. Say it naturally; if "
                    f"you slip, carry on, we transcribe what you actually "
                    f"said.\n\n")
            for r in chunk:
                f.write(f"## {r['id']} — {r['title']} (~{r['est_duration_sec']:.0f} s)\n\n")
                f.write("**हिंदी**\n\n")
                for s in r["sentences"]:
                    f.write(s["hi"] + "\n\n")
                f.write("**Hinglish**\n\n")
                for s in r["sentences"]:
                    f.write(s["rom"] + "\n\n")
                f.write("**English (reference translation, not read aloud)**\n\n")
                for s in r["sentences"]:
                    f.write(s["en"] + "\n\n")
                f.write("---\n\n")


def report(records, seen_sentences, failures, args, eased=None):
    durs = [r["est_duration_sec"] for r in records]
    by_scenario = collections.Counter(r["scenario"] for r in records)
    total_hours = sum(durs) / 3600.0
    repeated = {s: c for s, c in seen_sentences.items() if c > 1}
    print()
    print(f"scripts            {len(records)}")
    print(f"scenarios          {len(by_scenario)}")
    print(f"estimated audio    {total_hours:.1f} h")
    print(f"duration range     {min(durs):.1f}-{max(durs):.1f} s "
          f"(target {args.min_sec:.0f}-{args.max_sec:.0f})")
    print(f"distinct sentences {len(seen_sentences)}")
    print(f"  of which reused  {len(repeated)} "
          f"(max {max(seen_sentences.values()) if seen_sentences else 0} times)")
    if eased:
        total = sum(eased.values())
        names = {0: "unlike its scenario's others on every count",
                 1: "a shared shape or opener",
                 2: "wording overlap above the cap",
                 3: "no spread check left"}
        print("spread of scripts within their scenario:")
        for tier in sorted(eased):
            print(f"  {eased[tier]:5d} ({eased[tier] * 100.0 / total:4.1f} %) "
                  f"{names[tier]}")
    if failures:
        print(f"under quota ({len(failures)} scenarios):", failures)


if __name__ == "__main__":
    main()
