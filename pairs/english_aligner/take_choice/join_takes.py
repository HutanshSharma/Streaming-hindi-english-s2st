"""Join the word times of the chosen take of every Bulbul clip into one file: one row per clip.

    python join_takes.py --out clips.jsonl
    python join_takes.py --out clips.jsonl --check final/clips/clips.jsonl
    python join_takes.py --out clips.jsonl --audio-root .      also checks every chosen WAV against its sha256
    python join_takes.py --pairs bulbul_clips.jsonl.gz --words english_words.jsonl.gz --changed <redo folder>         --out clips.jsonl --check english_alignment.jsonl.gz    the same files under other names; .gz is read too

Inputs (paths as in our project; each can be given):
    <tts>/pairs.jsonl, <tts>/english_words.jsonl                 the full run and its alignment (71,747 clips)
    changed_english/pairs.jsonl, .../english_words.jsonl         the first redo of 76 clips and its alignment
    changed_english/take2/pairs.jsonl, .../english_words.jsonl   the second redo of 14 clips and its alignment
    changed_english/use.jsonl                                    the take chosen per redone clip (choose_takes.py)

Every clip keeps its original take unless use.jsonl names another; then both the clip's description (audio path,
sha256, request id, length) and its word times come from that take's folder. A redone clip also records the
original's sha256 and why it was redone ("replaces"). Rows are sorted by record and sentence.

This is step 1 of make_final.py with nothing else: no audio is linked or copied, so it runs from the JSON files
alone. Its output is the file delivered as final/clips/clips.jsonl (also handed over as word_times_per_clip.jsonl),
byte for byte; --check compares with such a file and says which rows differ.
"""
import argparse
import gzip
import hashlib
import json
import os
import sys

TTS = "english_speech_bulbul_v3_shubh/english_speech_bulbul_v3_shubh"
CHANGED = "changed_english"
SETTINGS = {"model": "bulbul:v3", "speaker": "shubh", "language_code": "en-IN", "speech_sample_rate": 24000,
            "pace": 1.0, "temperature": 0.6}


def read(path):
    return gzip.open(path, "rt", encoding="utf-8") if str(path).endswith(".gz") else open(path, encoding="utf-8")


def load(path):
    return {(r["record_id"], r["sentence"]): r for r in map(json.loads, filter(str.strip, read(path)))}


def join(tts, changed, use_path, audio_root=None, pairs_path=None, words_path=None):
    take_names = {tts: "original", changed: "redo 1", f"{changed}/take2": "redo 2", f"{changed}/take3": "redo 3"}
    pairs = load(pairs_path or f"{tts}/pairs.jsonl")
    words = load(words_path or f"{tts}/english_words.jsonl")
    chosen = {k: (tts, pairs[k], words[k]) for k in pairs}
    takes = {}
    for u in map(json.loads, filter(str.strip, read(use_path))):
        if u["use"] != "original":
            d = u["dir"].replace("\\", "/")
            d = changed + d[len(CHANGED):] if d.startswith(CHANGED) else d     # the redo folders, wherever they are
            if d not in takes:
                takes[d] = (load(f"{d}/pairs.jsonl"), load(f"{d}/english_words.jsonl"))
            k = (u["record_id"], u["sentence"])
            chosen[k] = (d, takes[d][0][k], takes[d][1][k])
    rows = []
    for k in sorted(chosen):
        d, p, w = chosen[k]
        assert p["bulbul"] == SETTINGS and p["target_text"] == " ".join(x["word"] for x in w["words"]), k
        if audio_root is not None:
            src = os.path.join(audio_root, d, p["audio"])
            assert hashlib.sha256(open(src, "rb").read()).hexdigest() == p["sha256"], f"sha256 mismatch: {src}"
        row = {"record_id": k[0], "sentence": k[1], "target_text": p["target_text"], "bulbul": SETTINGS,
               "audio": p["audio"], "seconds": p["seconds"], "sha256": p["sha256"], "request_id": p["request_id"],
               "created": p["created"], "take": take_names[d],
               "words": w["words"], "word_flags": w["flags"], "asr_similarity": w["asr_similarity"]}
        if "replaces" in p:
            row["replaces"] = {"sha256": p["replaces"]["sha256"], "reason": p["reason"]}
        rows.append(row)
    return rows


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tts", default=TTS, help="the full run's folder (pairs.jsonl, english_words.jsonl)")
    p.add_argument("--pairs", help="the full run's clip list, if not <tts>/pairs.jsonl (.gz is fine). A list in "
                   "which the redone rows were already swapped for the new takes works too: those rows come from the "
                   "redo folders either way")
    p.add_argument("--words", help="the full run's alignment, if not <tts>/english_words.jsonl (.gz is fine)")
    p.add_argument("--changed", default=CHANGED, help="folder of the first redo; the second is its take2/")
    p.add_argument("--use", default=None, help="the take choice (default <changed>/use.jsonl)")
    p.add_argument("--out", required=True)
    p.add_argument("--check", help="an existing joined file to compare with, row by row")
    p.add_argument("--audio-root", help="folder the take folders are in; checks every chosen WAV's sha256")
    a = p.parse_args()
    rows = join(a.tts.rstrip("/"), a.changed.rstrip("/"), a.use or f"{a.changed}/use.jsonl", a.audio_root,
                a.pairs, a.words)
    lines = [json.dumps(r, ensure_ascii=False) for r in rows]
    with open(a.out, "w", encoding="utf-8") as f:
        f.write("".join(line + "\n" for line in lines))
    redone = sum(r["take"] != "original" for r in rows)
    print(f"{len(rows)} clips ({len(rows) - redone} original take, {redone} redone) -> {a.out}")
    if a.check:
        theirs = read(a.check).read().splitlines()
        if theirs == lines:
            print(f"identical to {a.check}, row for row")
        else:
            bad = [i for i, (x, y) in enumerate(zip(lines, theirs)) if x != y]
            sys.exit(f"DIFFERENT from {a.check}: {len(lines)} rows here, {len(theirs)} there; "
                     f"{len(bad)} rows differ, first at row {bad[0] + 1 if bad else min(len(lines), len(theirs)) + 1}")


if __name__ == "__main__":
    main()
