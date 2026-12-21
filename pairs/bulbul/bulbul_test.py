"""Synthesize a few real English lines with Bulbul and measure its speaking rate.

    python bulbul_test.py                          10 lines, pace 1.0
    python bulbul_test.py --pace 1.0 1.1 1.2 1.3   the same 10 lines at each pace

The API key is typed in privately and is never printed or saved.
Audio and results go to data/bulbul_test/pace_<pace>/.
"""
import argparse
import base64
import csv
import io
import json
import os
import random
import sys
import time
import urllib.error
import urllib.request
import wave
from getpass import getpass

URL = "https://api.sarvam.ai/text-to-speech"
MANIFEST = "data/submitted/manifest_translated.jsonl"
# Fixed by the problem statement; pace and temperature are free but must be declared.
FIXED = {"model": "bulbul:v3", "speaker": "shubh", "language_code": "en-IN", "speech_sample_rate": 24000}


def pick(n, seed):
    rows = []
    with open(MANIFEST, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            for i, s in enumerate(r["sentences"]):
                words = len(s["en_text"].split())
                if 8 <= words <= 40 and not s["en_text"].endswith("..."):
                    rows.append((r["id"], i, s["en_text"], s["hi_end"] - s["hi_start"]))
    return random.Random(seed).sample(rows, n)


def synthesize(text, key, pace, temperature):
    body = json.dumps({"text": text, "pace": pace, "temperature": temperature, **FIXED}).encode("utf-8")
    for attempt in range(4):
        req = urllib.request.Request(URL, body, {"Content-Type": "application/json", "api-subscription-key": key})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return base64.b64decode(json.load(resp)["audios"][0])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 3:
                wait = e.headers.get("Retry-After", "")
                time.sleep(float(wait) if wait.isdigit() else 2 ** (attempt + 1))
                continue
            hint = {402: "credits used up", 403: "key not accepted", 400: "a setting was rejected"}.get(e.code, "")
            sys.exit(f"HTTP {e.code} {hint}\n{e.read().decode('utf-8', 'replace')[:500]}")


def run(rows, key, pace, temperature):
    out = f"data/bulbul_test/pace_{pace}"
    os.makedirs(out, exist_ok=True)
    results = []
    for rid, i, text, hi_sec in rows:
        audio = synthesize(text, key, pace, temperature)
        with wave.open(io.BytesIO(audio)) as w:
            rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
            frames = w.readframes(w.getnframes())
        if (rate, channels, width) != (24000, 1, 2):
            sys.exit(f"unexpected audio format: {rate} Hz, {channels} channels, {8 * width}-bit")
        sec, words = len(frames) / 48000, len(text.split())
        with open(f"{out}/{rid}_s{i}.wav", "wb") as f:
            f.write(audio)
        results.append((rid, i, words, round(sec, 2), round(words / sec, 2), round(hi_sec, 2), text))
        print(f"{rid} s{i}: {words:2} words  English {sec:5.2f} s  Hindi {hi_sec:5.2f} s  {words / sec:.2f} words/s")
    with open(f"{out}/results.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["id", "sentence", "words", "english_seconds", "words_per_second", "hindi_seconds", "text"])
        w.writerows(results)
    en, hi = sum(r[3] for r in results), sum(r[5] for r in results)
    print(f"\nBulbul at pace {pace}: {sum(r[2] for r in results) / en:.2f} words/s; "
          f"English is {en / hi:.2f}x as long as the Hindi\nSaved in {out}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--n", type=int, default=10)
    p.add_argument("--pace", type=float, nargs="+", default=[1.0])
    p.add_argument("--temperature", type=float, default=0.6)
    p.add_argument("--seed", type=int, default=0)
    a = p.parse_args()

    rows = pick(a.n, a.seed)
    chars = sum(len(r[2]) for r in rows) * len(a.pace)
    print(f"{a.n} lines at pace {a.pace}: {chars} characters will be billed (about Rs {chars * 3 / 1000:.2f} + tax)")
    key = getpass("Sarvam API key (hidden): ").strip()
    if not key:
        sys.exit("no key given")
    for pace in a.pace:
        print()
        run(rows, key, pace, a.temperature)


if __name__ == "__main__":
    main()
