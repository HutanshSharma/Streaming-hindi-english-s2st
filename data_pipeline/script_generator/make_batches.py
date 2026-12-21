# Split the corpus into plain-text batches for recording.
#
#     python make_batches.py                 # 60 scripts per file
#     python make_batches.py --per 40        # or any other size
#     python make_batches.py --order scenario
#
# Each file holds whole scripts, never half of one. Every script carries a header
# with its id, what the call is about and how long it should take to read, then
# the same words three times over: Devanagari, Hinglish and English.
#
# The speaker reads the Hindi or the Hinglish, whichever they read faster — the
# two are the same sentences. The English is the reference translation and is
# not read aloud.

import argparse
import collections
import io
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
RULE = "=" * 72
THIN = "-" * 72

# A plain text file has no bold, so the instruction that matters most is set
# off in a box instead, and repeated at the head of every script -- a speaker
# on script forty will never scroll back to the top of the file.
_SHOUT = "STICK TO THE SCRIPT AND MAKE NO CHANGES BY YOURSELF"
_STARS = "*" * 72
BANNER = (f"{_STARS}\n"
          f"*{_SHOUT.center(70)}*\n"
          f"{_STARS}\n\n")


# Deal the scripts into batches so no batch is one subject.
#
# A batch goes to one speaker, so a batch of consecutive ids -- which are
# numbered by scenario -- would put every script of a scenario in one voice,
# and teach the model that this subject sounds like this person. So each
# scenario's scripts are dealt into different batches, and each batch ends up
# holding sixty different subjects.
def spread(recs, per):
    n_batches = -(-len(recs) // per)
    by = collections.defaultdict(list)
    for r in recs:
        by[r["scenario"]].append(r)

    # The scenarios with the most scripts are dealt first: they need the most
    # different batches, and the room for them runs out as the batches fill.
    order = sorted(by, key=lambda s: (-len(by[s]), s))
    bins = [[] for _ in range(n_batches)]
    held = [set() for _ in range(n_batches)]
    start = 0
    for sid in order:
        for r in by[sid]:
            cand = sorted(range(n_batches),
                          key=lambda b: (len(bins[b]), (b - start) % n_batches))
            room = [b for b in cand if len(bins[b]) < per]
            pick = next((b for b in room if sid not in held[b]), room[0])
            bins[pick].append(r)
            held[pick].add(sid)
            start = (pick + 1) % n_batches

    # Within a batch the order is shuffled too, so the speaker does not read
    # one subject straight after another of the same kind. Fixed seed, so the
    # batches come out the same on every run.
    rng = random.Random(20261022)
    for b in bins:
        rng.shuffle(b)
    return bins


def load():
    path = os.path.join(OUT, "scripts.jsonl")
    return [json.loads(l) for l in io.open(path, encoding="utf-8")]


def write_batch(path, batch, n, total, per):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{RULE}\n")
        f.write(f"RECORDING BATCH {n} OF {total}\n")
        subjects = len({r["scenario"] for r in batch})
        f.write(f"{len(batch)} scripts, on {subjects} different subjects\n")
        f.write(f"{RULE}\n\n")
        f.write(BANNER)
        f.write("Read the HINDI or the HINGLISH, whichever you read faster.\n")
        f.write("They are the same sentences, written in two scripts.\n")
        f.write("The ENGLISH is the reference translation; do not read it aloud.\n\n")
        f.write("Where the Hindi writes a number as figures, say it the way\n")
        f.write("the HINGLISH line spells it out -- so 880 is \"eight eight\n")
        f.write("zero\", not \"eight hundred eighty\" and not the Hindi words.\n\n")
        f.write("Read the words as they are written. Do not reword a sentence,\n")
        f.write("leave anything out, or add anything of your own.\n\n")
        f.write("Say it naturally, and if you stumble over a word, carry on\n")
        f.write("rather than starting again -- we transcribe what you actually\n")
        f.write("said. That is about an accidental slip, not about changing\n")
        f.write("the script.\n\n")
        f.write("One speaker per recording. Save each one as its script id,\n")
        f.write("for example " + batch[0]["id"] + ".wav\n\n")

        for r in batch:
            f.write(f"{RULE}\n")
            f.write(f"{r['id']}   |   {r['title']}   |   about "
                    f"{r['est_duration_sec']:.0f} seconds\n")
            f.write(f"*** {_SHOUT} ***\n")
            f.write(f"{RULE}\n\n")

            f.write("HINDI\n")
            f.write(f"{THIN}\n")
            for s in r["sentences"]:
                f.write(s["hi"] + "\n")
            f.write("\n")

            f.write("HINGLISH\n")
            f.write(f"{THIN}\n")
            for s in r["sentences"]:
                f.write(s["rom"] + "\n")
            f.write("\n")

            f.write("ENGLISH (reference translation, not read aloud)\n")
            f.write(f"{THIN}\n")
            for s in r["sentences"]:
                f.write(s["en"] + "\n")
            f.write("\n\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--per", type=int, default=60,
                    help="scripts per file (default 60)")
    ap.add_argument("--order", choices=["spread", "id", "scenario"],
                    default="spread",
                    help="'spread' deals each subject across different "
                         "batches, so no subject is recorded in one voice; "
                         "'id' and 'scenario' keep them together")
    ap.add_argument("--dir", default="batches")
    ap.add_argument("--only", default=None,
                    help="write only these batches, e.g. 24-50,56-60; the "
                         "rest are left exactly as they are, for when some "
                         "have already gone out to speakers")
    args = ap.parse_args()

    recs = load()
    if args.order == "scenario":
        recs.sort(key=lambda r: (r["scenario"], r["id"]))

    out_dir = os.path.join(OUT, args.dir)
    os.makedirs(out_dir, exist_ok=True)

    only = None
    if args.only:
        only = set()
        for part in args.only.split(","):
            part = part.strip()
            if not part:
                continue
            if "-" in part:
                a, b = part.split("-", 1)
                only.update(range(int(a), int(b) + 1))
            else:
                only.add(int(part))

    if only is None:
        for old in os.listdir(out_dir):
            if old.endswith(".txt"):
                os.remove(os.path.join(out_dir, old))

    if args.order == "spread":
        chunks = spread(recs, args.per)
    else:
        chunks = [recs[i:i + args.per]
                  for i in range(0, len(recs), args.per)]
    written = 0
    for n, batch in enumerate(chunks, 1):
        if only is not None and n not in only:
            continue
        write_batch(os.path.join(out_dir, f"batch_{n:03d}.txt"),
                    batch, n, len(chunks), args.per)
        written += 1

    # a tracker so it is clear which batch went to which speaker
    with io.open(os.path.join(out_dir, "batches.csv"), "w",
                 encoding="utf-8", newline="") as f:
        f.write("batch,file,scripts,subjects,minutes_of_audio,"
                "speaker_code,recorded_on\n")
        for n, batch in enumerate(chunks, 1):
            mins = sum(r["est_duration_sec"] for r in batch) / 60.0
            subjects = len({r["scenario"] for r in batch})
            f.write(f"{n},batch_{n:03d}.txt,{len(batch)},{subjects},"
                    f"{mins:.0f},,\n")

    # Which batch each script went into, so a recording can be traced back to
    # the speaker who was given it. The ids inside a batch are no longer a
    # range, so this is the only place that mapping is written down.
    with io.open(os.path.join(out_dir, "script_batch.csv"), "w",
                 encoding="utf-8", newline="") as f:
        f.write("script_id,batch,scenario\n")
        for n, batch in enumerate(chunks, 1):
            for r in sorted(batch, key=lambda x: x["id"]):
                f.write(f"{r['id']},{n},{r['scenario']}\n")

    total_min = sum(r["est_duration_sec"] for r in recs) / 60.0
    print(f"scripts        {len(recs)}")
    print(f"files written  {written} of {len(chunks)}, "
          f"up to {args.per} scripts each")
    if only is not None:
        print(f"left untouched {len(chunks) - written} batches already sent")
    print(f"folder         {out_dir}")
    print(f"audio per file about {total_min / len(chunks):.0f} minutes "
          f"({total_min / 60:.1f} h in all)")


if __name__ == "__main__":
    main()
