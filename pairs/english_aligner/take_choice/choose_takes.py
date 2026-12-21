"""Which Bulbul clips to synthesize again, and which take each redone clip uses.

    python choose_takes.py candidates    -> <tts>/tts_resynth_candidates.csv  the 76 badly spoken clips
    python choose_takes.py take2         -> changed_english/take2_candidates.csv  the 14 clips given a second redo
    python choose_takes.py choose        -> changed_english/use.jsonl  the take chosen for each of the 76

These three steps were first run as one-off commands on 30 November 2026; this file holds the same code, and
running it rebuilds the three files exactly as they were delivered. The order of work was:

1. align_english.py on all 71,747 clips             -> <tts>/english_words.jsonl
2. choose_takes.py candidates                        76 clips
3. resynth_tts.py                                    -> changed_english/ (one new take of each)
4. align_english.py --pairs changed_english/pairs.jsonl --root changed_english --out changed_english/english_words.jsonl
5. choose_takes.py take2                             14 clips where the new take was no better, or both were poor
6. resynth_tts.py --candidates changed_english/take2_candidates.csv --out changed_english/take2
7. align_english.py on changed_english/take2 the same way
8. choose_takes.py choose                            the best of up to three takes per clip
9. make_final.py (or join_takes.py)                  one row per clip, with the chosen take's word times

Rules:

candidates  A clip of at least 6 words is "extra speech" when the recogniser heard over 1.35 times the letters
            of its text, or the clip is over 1.8 times as long as its text needs (0.01 s + 0.0516 s per
            character, Bulbul's measured rate at pace 1.0). A clip of at least 8 words is "heard very
            differently" when asr_similarity is below 0.6.
take2       After the first redo: the clips whose new take scored lower than the original (asr_similarity), and
            the clips where both takes scored below 0.6.
choose      Each take scores asr_similarity - 0.3 x (length ratio above 1.4); the highest score wins, and on a tie
            a redone take wins over the original. "listen" marks a winner still below 0.6 asr_similarity. The two
            clips that stayed below it (rec-008177 s2, rec-019259 s6) were listened to on 1 December 2026 and are
            fine; that is recorded in CHECKED_BY_EAR, so the file says it.
"""
import argparse
import csv
import json
import sys

TTS = "english_speech_bulbul_v3_shubh/english_speech_bulbul_v3_shubh"
CHANGED = "changed_english"
TAKE2 = "changed_english/take2"
SPLIT = "stitched_english/split.json"
CHECKED_BY_EAR = {("rec-008177", 2), ("rec-019259", 6)}
EAR_NOTE = "2026-12-01: sounds right; the low score is the English recognizer, not the audio"


def load(path):
    return {(r["record_id"], r["sentence"]): r for r in map(json.loads, open(path, encoding="utf-8"))}


def expected_seconds(text):
    return 0.01 + 0.0516 * len(text)


def candidates(tts, split_path):
    pairs = load(f"{tts}/pairs.jsonl")
    split = json.load(open(split_path, encoding="utf-8"))["split"]
    out = []
    for r in map(json.loads, open(f"{tts}/english_words.jsonl", encoding="utf-8")):
        p = pairs[(r["record_id"], r["sentence"])]
        t = p["target_text"]
        said = sum(ch.isalpha() for ch in t)
        hr = len(r["asr_text"].replace(" ", "")) / max(said, 1)
        lr = r["duration"] / expected_seconds(t)
        nw = len(t.split())
        why = ("extra speech" if nw >= 6 and (hr > 1.35 or lr > 1.8)
               else "heard very differently" if nw >= 8 and r["asr_similarity"] < 0.6 else None)
        if why:
            out.append([r["record_id"], r["sentence"], split[r["record_id"]], why, r["asr_similarity"], round(lr, 2),
                        round(hr, 2), r["duration"], p["audio"], t, r["asr_text"]])
    path = f"{tts}/tts_resynth_candidates.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "sentence", "part", "why", "asr_similarity", "length_ratio", "heard_ratio", "seconds",
                    "audio", "target_text", "heard"])
        w.writerows(out)
    print(f"{len(out)} candidates -> {path}")


def take2(tts, changed):
    old, new = load(f"{tts}/english_words.jsonl"), load(f"{changed}/english_words.jsonl")
    pairs = load(f"{changed}/pairs.jsonl")
    redo = []
    for k, n in sorted(new.items()):
        o = old[k]
        worse = n["asr_similarity"] < o["asr_similarity"]
        poor = max(n["asr_similarity"], o["asr_similarity"]) < 0.6
        if worse or poor:
            redo.append((k, worse, max(o["asr_similarity"], n["asr_similarity"])))
    path = f"{changed}/take2_candidates.csv"
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "sentence", "target_text", "why", "asr_similarity", "length_ratio"])
        for k, worse, best in redo:
            why = "new take scored lower than the original" if worse else "both takes scored below 0.6"
            w.writerow([k[0], k[1], pairs[k]["target_text"], why, best, ""])
    print(f"{len(redo)} clips for a second redo -> {path}")


def choose(tts, changed, take2_dir):
    takes = {"original": load(f"{tts}/english_words.jsonl"), "changed": load(f"{changed}/english_words.jsonl"),
             "take2": load(f"{take2_dir}/english_words.jsonl")}
    dirs = {"original": tts, "changed": changed, "take2": take2_dir}
    texts = {k: p["target_text"] for k, p in load(f"{changed}/pairs.jsonl").items()}
    out, wins = [], {name: 0 for name in takes}
    for k in sorted(texts):
        exp = expected_seconds(texts[k])
        cand = {}
        for name, d in takes.items():
            if k in d:
                sim, ratio = d[k]["asr_similarity"], d[k]["duration"] / exp
                cand[name] = {"asr_similarity": sim, "length_ratio": round(ratio, 2),
                              "score": round(sim - 0.3 * max(0.0, ratio - 1.4), 4)}
        best = max(cand, key=lambda t: (cand[t]["score"], t != "original"))
        wins[best] += 1
        u = {"record_id": k[0], "sentence": k[1], "use": best, "dir": dirs[best], "takes": cand,
             "rule": "highest asr_similarity - 0.3 x (length ratio above 1.4)",
             "listen": cand[best]["asr_similarity"] < 0.6}
        if u["listen"] and k in CHECKED_BY_EAR:
            u["listen"] = False
            u["checked_by_ear"] = EAR_NOTE
        out.append(u)
    path = f"{changed}/use.jsonl"
    with open(path, "w", encoding="utf-8") as f:
        for u in out:
            f.write(json.dumps(u) + "\n")
    print(f"chosen of {len(out)}: {wins}; still to listen to: {[u['record_id'] for u in out if u['listen']]} -> {path}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("step", choices=["candidates", "take2", "choose"])
    p.add_argument("--tts", default=TTS, help="the full Bulbul run: pairs.jsonl and english_words.jsonl")
    p.add_argument("--changed", default=CHANGED, help="the first redo: pairs.jsonl and english_words.jsonl")
    p.add_argument("--take2", default=TAKE2, help="the second redo: pairs.jsonl and english_words.jsonl")
    p.add_argument("--split", default=SPLIT, help="train / dev / test split (for the 'part' column)")
    a = p.parse_args()
    if a.step == "candidates":
        candidates(a.tts, a.split)
    elif a.step == "take2":
        take2(a.tts, a.changed)
    else:
        choose(a.tts, a.changed, a.take2)


if __name__ == "__main__":
    main()
