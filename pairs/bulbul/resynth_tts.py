"""Synthesize again the Bulbul clips the checks found badly spoken, into changed_english/.

    python resynth_tts.py
    python resynth_tts.py --candidates changed_english/take2_candidates.csv --out changed_english/take2

Reads the candidate list (tts_resynth_candidates.csv in the TTS folder) and asks Bulbul again for each line,
with exactly the same text and settings as the original run (bulbul:v3, shubh, en-IN, 24 kHz, pace 1.0,
temperature 0.6). A new request gives a new take; nothing else changes. The originals are left untouched:

    changed_english/audio/<NNN>/<record>_sNN_en.wav   the new takes, same relative paths as the originals
    changed_english/pairs.jsonl                        one line per new take, same fields as the original
                                                       pairs.jsonl plus "replaces" (the original's path, sha256)
                                                       and "reason" (why it was redone)

Anything that uses the clips (alignment, stitching, training pairs) takes a clip from changed_english when one
exists there. The API key is typed into a hidden prompt and is never printed or saved. Run it again to resume.
"""
import base64
import csv
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
import wave
from datetime import datetime, timezone
from getpass import getpass

TTS = "english_speech_bulbul_v3_shubh/english_speech_bulbul_v3_shubh"
OUT = "changed_english"
URL = "https://api.sarvam.ai/text-to-speech"
SETTINGS = {"model": "bulbul:v3", "speaker": "shubh", "language_code": "en-IN", "speech_sample_rate": 24000,
            "pace": 1.0, "temperature": 0.6}


def synthesize(text, key):
    body = json.dumps({"text": text, **SETTINGS}).encode("utf-8")
    for attempt in range(6):
        time.sleep(1.1)                                       # under 60 requests a minute
        req = urllib.request.Request(URL, body, {"Content-Type": "application/json", "api-subscription-key": key})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                j = json.load(resp)
                return base64.b64decode(j["audios"][0]), j.get("request_id")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 5:
                wait = e.headers.get("Retry-After", "")
                time.sleep(float(wait) if wait.isdigit() else 2 ** (attempt + 1))
                continue
            hint = {402: "credits used up", 403: "key not accepted", 400: "a setting was rejected"}.get(e.code, "")
            sys.exit(f"HTTP {e.code} {hint}\n{e.read().decode('utf-8', 'replace')[:300]}\nRun it again to resume.")
        except urllib.error.URLError as e:
            if attempt < 5:
                time.sleep(2 ** (attempt + 1))
                continue
            sys.exit(f"network error: {e}\nRun it again to resume.")


def main():
    import argparse
    global OUT
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--candidates", default=f"{TTS}/tts_resynth_candidates.csv")
    ap.add_argument("--out", default=OUT, help="folder for these takes (a later take goes in its own folder)")
    a = ap.parse_args()
    OUT = a.out
    with open(a.candidates, encoding="utf-8-sig") as f:
        cands = list(csv.DictReader(f))
    orig = {(p["record_id"], p["sentence"]): p for p in map(json.loads, open(f"{TTS}/pairs.jsonl", encoding="utf-8"))}
    os.makedirs(OUT, exist_ok=True)
    index = f"{OUT}/pairs.jsonl"
    done = set()
    if os.path.exists(index):
        done = {(p["record_id"], p["sentence"]) for p in map(json.loads, open(index, encoding="utf-8"))}
    todo = [c for c in cands if (c["record_id"], int(c["sentence"])) not in done]
    chars = sum(len(c["target_text"]) for c in todo)
    print(f"{len(cands)} clips to redo, {len(done)} done; {len(todo)} now, {chars} characters "
          f"(about Rs {chars * 3 / 1000:.0f} + tax)")
    if not todo:
        return
    key = getpass("Sarvam API key (hidden): ").strip()
    if not key:
        sys.exit("no key given")
    with open(index, "a", encoding="utf-8") as out:
        for n, c in enumerate(todo, 1):
            k = (c["record_id"], int(c["sentence"]))
            p = orig[k]
            assert p["target_text"] == c["target_text"] and p["bulbul"] == SETTINGS, k
            audio, request_id = synthesize(p["target_text"], key)
            with wave.open(io.BytesIO(audio)) as w:
                fmt = (w.getframerate(), w.getnchannels(), w.getsampwidth())
                seconds = w.getnframes() / w.getframerate()
            if fmt != (24000, 1, 2):
                sys.exit(f"unexpected audio format {fmt} for {k}")
            path = f"{OUT}/{p['audio']}"
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path + ".part", "wb") as f:
                f.write(audio)
            os.replace(path + ".part", path)
            row = {"record_id": p["record_id"], "sentence": p["sentence"], "target_text": p["target_text"],
                   "bulbul": SETTINGS, "audio": p["audio"], "seconds": round(seconds, 3),
                   "sha256": hashlib.sha256(audio).hexdigest(), "request_id": request_id,
                   "created": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "replaces": {"audio": f"{TTS}/{p['audio']}", "sha256": p["sha256"], "seconds": p["seconds"]},
                   "reason": f"{c['why']} (asr similarity {c['asr_similarity']}"
                             + (f", length x{c['length_ratio']})" if c.get("length_ratio") else ")")}
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            print(f"{n}/{len(todo)} {k[0]} s{k[1]:02d}: {p['seconds']:.2f}s -> {seconds:.2f}s", flush=True)
    print(f"done: new takes in {OUT}/")


if __name__ == "__main__":
    main()
