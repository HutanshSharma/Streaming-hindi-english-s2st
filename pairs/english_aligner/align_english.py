"""Word times for the English Bulbul clips: when each word of the target text is spoken.

    python align_english.py --pairs tts/pairs.jsonl --root tts --out tts/english_words.jsonl

--pairs is the TTS run's list, one JSON line per clip with record_id, sentence, target_text and audio (a 24 kHz
mono 16-bit WAV, path relative to --root). Every clip gets one output line:

    {"record_id": "rec-000001", "sentence": 0, "audio": "audio/rec-000001/s00.wav", "duration": 3.421,
     "words": [{"word": "Impress", "start": 0.06, "end": 0.48}, ...], "flags": {"3": ["disagree"]},
     "asr_text": "...", "asr_similarity": 0.97, "stats": {...}}

"words" are the target text split on spaces, in order, so they match the text the model is trained on. Times
are seconds from the start of the clip; the pair builder adds each clip's offset in the English target track.
They are ordered, non-overlapping, at least 1 ms each, non-negative and inside the clip, in whole ms. Run it
again to resume; clips already in --out are skipped.
"""
import argparse
import collections
import json
import math
import os
import sys
import time
import wave

import numpy as np
import torch
import torchaudio.functional as AF

from english_alignment.aligner import EnglishWordAligner

CHECK_THRESHOLD = 0.85   # asr_similarity below this: flagged for a listen (not dropped)


def read_wav(path):
    with wave.open(path) as w:
        fmt = (w.getframerate(), w.getnchannels(), w.getsampwidth())
        if fmt != (24000, 1, 2):
            raise ValueError(f"expected 24 kHz mono 16-bit, got {fmt}")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    duration = math.floor(len(x) / 24000 * 1000) / 1000
    wave_16k = AF.resample(torch.from_numpy(x), 24000, 16000).numpy()
    return wave_16k, duration


def check_times(times, duration):
    previous = 0.0
    for s, e in times:
        assert 0 <= previous <= s < e <= duration + 1e-9, (s, e, previous, duration)
        previous = e


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--pairs", required=True)
    p.add_argument("--root", required=True, help="folder the pairs' audio paths are relative to")
    p.add_argument("--out", required=True)
    p.add_argument("--device", default="cuda")
    p.add_argument("--limit", type=int)
    a = p.parse_args()

    with open(a.pairs, encoding="utf-8") as f:
        pairs = [json.loads(line) for line in f if line.strip()]
    done = set()
    if os.path.exists(a.out):
        with open(a.out, encoding="utf-8") as f:
            done = {(r["record_id"], r["sentence"]) for r in map(json.loads, f) if "words" in r}
    todo = [r for r in pairs if (r["record_id"], r["sentence"]) not in done][: a.limit]
    print(f"{len(pairs)} clips, {len(done)} already aligned, {len(todo)} to do", flush=True)
    if not todo:
        return

    aligner = EnglishWordAligner(a.device)
    print("models:", aligner.sources, "on", aligner.device, flush=True)
    flags, low, failed, t0 = collections.Counter(), 0, 0, time.time()
    with open(a.out, "a", encoding="utf-8") as out:
        for n, r in enumerate(todo, 1):
            row = {"record_id": r["record_id"], "sentence": r["sentence"], "audio": r["audio"]}
            try:
                wave_16k, duration = read_wav(os.path.join(a.root, r["audio"]))
                words = r["target_text"].split()
                al = aligner.align(wave_16k, words, duration)
                check_times(al.times, duration)
            except (ValueError, RuntimeError, OSError) as e:
                failed += 1
                row["error"] = str(e)
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                continue
            word_flags = {str(i): f for i, f in enumerate(al.word_flags) if f}
            if al.asr_similarity < CHECK_THRESHOLD:
                word_flags["clip"] = ["asr_mismatch"]
                low += 1
            for f in al.word_flags:
                flags.update(f)
            row.update(duration=duration,
                       words=[{"word": w, "start": s, "end": e} for w, (s, e) in zip(words, al.times)],
                       flags=word_flags, asr_text=al.asr_text, asr_similarity=al.asr_similarity, stats=al.stats)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            if n % 100 == 0 or n == len(todo):
                out.flush()
                rate = n / (time.time() - t0)
                print(f"{n}/{len(todo)}  {rate:.1f} clips/s  about {(len(todo) - n) / rate / 60:.0f} min left", flush=True)
    print(f"done: {len(todo) - failed} aligned, {failed} failed, {low} below asr similarity {CHECK_THRESHOLD}; "
          f"word flags: {dict(flags)}")


if __name__ == "__main__":
    main()
