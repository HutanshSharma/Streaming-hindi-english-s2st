"""Compare Bulbul temperatures (and paces) on the same lines, several takes each.

    python bulbul_temp_test.py

Every take is transcribed with Sarvam speech-to-text, to see whether the words come out clearly.
The API key is typed in privately and is never printed or saved. Run it again to resume.
Audio and results go to data/bulbul_temp_test/.
"""
import argparse
import io
import json
import os
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
import wave
from concurrent.futures import ThreadPoolExecutor
from getpass import getpass

import bulbul_test as bt

STT_URL = "https://api.sarvam.ai/speech-to-text"
OUT = "data/bulbul_temp_test"
NUMBER = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|"
                    r"sixty|seventy|eighty|ninety|hundred|thousand|lakh|crore|percent)\b", re.I)


class Pacer:
    """Starts calls at least `gap` seconds apart, to stay under 60 a minute."""

    def __init__(self, gap):
        self.gap, self.next, self.lock = gap, 0.0, threading.Lock()

    def wait(self):
        with self.lock:
            now = time.monotonic()
            start = max(now, self.next)
            self.next = start + self.gap
        time.sleep(start - now)


TTS_PACER, STT_PACER = Pacer(1.1), Pacer(1.1)


def pick_lines(seed):
    """The 10 lines of the pace test, plus 10 number-heavy lines."""
    first = bt.pick(10, 0)
    seen = {(r[0], r[1]) for r in first}
    rows = []
    with open(bt.MANIFEST, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            for i, s in enumerate(r["sentences"]):
                t = s["en_text"]
                if 8 <= len(t.split()) <= 30 and not t.endswith("...") and len(NUMBER.findall(t)) >= 3 \
                        and (r["id"], i) not in seen:
                    rows.append((r["id"], i, t, s["hi_end"] - s["hi_start"]))
    return first + random.Random(seed).sample(rows, 10)


def transcribe(audio, key):
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in (("model", "saaras:v4"), ("mode", "verbatim"), ("language_code", "en-IN")):
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="a.wav"\r\n'
                 "Content-Type: audio/wav\r\n\r\n".encode() + audio + f"\r\n--{boundary}--\r\n".encode())
    for attempt in range(6):
        STT_PACER.wait()
        req = urllib.request.Request(STT_URL, b"".join(parts), {
            "Content-Type": f"multipart/form-data; boundary={boundary}", "api-subscription-key": key})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.load(resp)["transcript"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503) and attempt < 5:
                wait = e.headers.get("Retry-After", "")
                time.sleep(float(wait) if wait.isdigit() else 2 ** (attempt + 1))
                continue
            raise RuntimeError(f"speech-to-text HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}") from None


def one(job, key):
    (rid, i, text, hi_sec), pace, temp, take = job
    stem = f"{OUT}/p{pace}_t{temp}/{rid}_s{i}_take{take}"
    if os.path.exists(stem + ".json"):
        return
    os.makedirs(os.path.dirname(stem), exist_ok=True)
    if os.path.exists(stem + ".wav"):
        with open(stem + ".wav", "rb") as f:
            audio = f.read()
    else:
        TTS_PACER.wait()
        try:
            audio = bt.synthesize(text, key, pace, temp)
        except SystemExit as e:
            raise RuntimeError(str(e)) from None
        with open(stem + ".wav", "wb") as f:
            f.write(audio)
    with wave.open(io.BytesIO(audio)) as w:
        fmt = (w.getframerate(), w.getnchannels(), w.getsampwidth())
        sec = len(w.readframes(w.getnframes())) / 48000
    if fmt != (24000, 1, 2):
        raise RuntimeError(f"unexpected audio format {fmt}")
    row = {"id": rid, "sentence": i, "pace": pace, "temperature": temp, "take": take, "seconds": round(sec, 3),
           "hindi_seconds": round(hi_sec, 3), "text": text, "transcript": transcribe(audio, key)}
    with open(stem + ".json", "w", encoding="utf-8") as f:
        json.dump(row, f, ensure_ascii=False)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--pace", type=float, nargs="+", default=[1.0, 0.9])
    p.add_argument("--temperature", type=float, nargs="+", default=[0.1, 0.3, 0.6])
    p.add_argument("--takes", type=int, default=2)
    a = p.parse_args()

    lines = pick_lines(0)
    # ordered by take and line, so every condition progresses together
    jobs = [(line, pace, temp, take) for take in range(1, a.takes + 1) for line in lines
            for pace in a.pace for temp in a.temperature]
    chars = sum(len(j[0][2]) for j in jobs)
    print(f"{len(lines)} lines x paces {a.pace} x temperatures {a.temperature} x {a.takes} takes = {len(jobs)} clips")
    print(f"at most {chars} characters of Bulbul (about Rs {chars * 3 / 1000:.0f}) plus about "
          f"{chars / 18 / 60:.0f} min of speech-to-text (about Rs {chars / 18 / 60 * .49:.0f}), + tax")
    key = getpass("Sarvam API key (hidden): ").strip()
    if not key:
        sys.exit("no key given")
    done, failed = 0, None
    with ThreadPoolExecutor(4) as ex:
        futures = [ex.submit(one, j, key) for j in jobs]
        for f in futures:
            try:
                f.result()
            except RuntimeError as e:
                failed = str(e)
                for g in futures:
                    g.cancel()
                break
            done += 1
            if done % 20 == 0:
                print(f"{done}/{len(jobs)}", flush=True)
    if failed:
        sys.exit(f"stopped: {failed}\nRun it again to resume.")
    print(f"DONE: {done} clips saved in {OUT}")


if __name__ == "__main__":
    main()
