#!/usr/bin/env python3
"""Synthesize the English side of the Part A dataset with Sarvam Bulbul.

One API request per sentence. The text is sent exactly as it is in the manifest
and the returned WAV bytes are saved exactly as they arrive: nothing is cleaned,
trimmed, resampled or normalised here.

Output (default: english_speech_bulbul_v3_shubh/ beside the folder of this script, so the audio,
which must not be published, stays out of the code folder)
    audio/<NNN>/<record id>_s<NN>_en.wav   NNN = first three digits of the record number, the same
                                           buckets as the Hindi audio (audio/017/rec-017490.wav), e.g.
                                           audio/017/rec-017490_s00_en.wav = record 017490, sentence 0
    pairs.jsonl                  one line per finished sentence (settings evidence)
    failures.jsonl               sentences that failed permanently, with the error
    flags.csv                    clips that look wrong (never stops the run)
    pairs_superseded.jsonl       older lines of sentences that were synthesized again
    summary.txt                  the last summary printed

API key: environment variable SARVAM_API_KEY, or a hidden prompt if it is not
set. The key is never printed, logged or written anywhere.

Typical use (PowerShell)
    python bulbul_tts.py --dry-run --limit-records 500     # count only, no key, no requests
    python bulbul_tts.py --limit-records 500               # pilot
    python bulbul_tts.py --limit-records 500 --listen 10   # copy 10 random pilot clips to <out>/listen/
    python bulbul_tts.py                                   # full run; rerun the same line to resume
    python bulbul_tts.py --summary                         # summary only

Python 3.8 or newer, nothing to install.
"""
import argparse
import array
import base64
import csv
import datetime
import email.utils
import getpass
import hashlib
import http.client
import io
import json
import os
import queue
import random
import re
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# Fixed settings. The problem statement requires bulbul:v3, speaker shubh,
# en-IN and 24 kHz for all English target audio; pace and temperature are free
# but must be declared. These exact values are sent with every request and
# written to every line of pairs.jsonl. Do not change them.
# ---------------------------------------------------------------------------
API_URL = "https://api.sarvam.ai/text-to-speech"
KEY_ENV = "SARVAM_API_KEY"  # name of the environment variable that holds the key
BULBUL = {
    "model": "bulbul:v3",
    "speaker": "shubh",
    "language_code": "en-IN",
    "speech_sample_rate": 24000,
    "pace": 1.0,
    "temperature": 0.6,
}
MAX_CHARS = 2500                    # API limit for `text`

DEFAULT_MANIFEST = HERE.parent / "retranslation" / "retranslation" / "output_audited" / "manifest.jsonl"
DEFAULT_OUT = HERE.parent / "english_speech_bulbul_v3_shubh"

# Checks on every clip (flags only).
SECONDS_PER_CHAR = 0.0516           # measured at these settings (about 3.75 words/s)
SHORT_RATIO = 0.5                   # flag "short" below 0.5 x expected length
LONG_RATIO = 2.0                    # flag "long" above 2 x expected length
MAX_EDGE_SILENCE = 1.0              # flag more than 1 s of silence at either end
SILENCE_REL = 0.02                  # "silence" = 10 ms frames whose peak is under 2% of the clip peak

# Retries.
MAX_TRIES = 5                       # 500/502/503/504, timeouts, dropped connections
MAX_429 = 30                        # 429s tolerated for one sentence before it is given up
RETRY_AFTER_CAP = 300.0             # never sleep longer than this on one Retry-After

RUPEES_PER_1000_CHARS = 3.0         # pay-as-you-go price, before tax; used for estimates only
BYTES_PER_SECOND = 48000            # 24 kHz, mono, 16-bit

PAIRS = "pairs.jsonl"
SUPERSEDED = "pairs_superseded.jsonl"
FAILURES = "failures.jsonl"
FLAGS = "flags.csv"
SUMMARY = "summary.txt"
FLAG_COLUMNS = ["record_id", "sentence", "audio", "flags", "chars", "seconds", "expected_seconds",
                "ratio", "lead_silence", "trail_silence", "sample_rate", "channels", "bits", "sha256"]

EXIT_OK, EXIT_SOME_FAILED, EXIT_STOPPED, EXIT_PREFLIGHT, EXIT_INTERRUPTED = 0, 1, 2, 3, 130


def say(msg=""):
    print(msg, flush=True)


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def clock():
    return datetime.datetime.now().strftime("%H:%M:%S")


def hms(seconds):
    seconds = int(max(0, seconds))
    return "%d:%02d:%02d" % (seconds // 3600, seconds % 3600 // 60, seconds % 60)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def audio_rel(record_id, index):
    """audio/017/rec-017490_s00_en.wav: bucketed like the Hindi audio, and the name says what the clip is."""
    m = re.match(r"^rec-(\d{3})\d+$", record_id)
    return "audio/%s/%s_s%02d_en.wav" % (m.group(1) if m else "other", record_id, index)


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------
def load_manifest(path):
    """Return [(record id, [en_text, ...]), ...] in manifest order."""
    records, seen, problems = [], set(), []
    with open(path, encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            if not line.strip():
                continue
            rec = json.loads(line)
            rid = rec["id"]
            if rid in seen:
                problems.append("line %d: duplicate record id %s" % (line_no, rid))
            seen.add(rid)
            texts = []
            for i, sent in enumerate(rec["sentences"]):
                text = sent.get("en_text")
                if not isinstance(text, str) or not text.strip():
                    problems.append("%s sentence %d: en_text is empty" % (rid, i))
                elif len(text) > MAX_CHARS:
                    problems.append("%s sentence %d: %d characters, over the API limit of %d"
                                    % (rid, i, len(text), MAX_CHARS))
                texts.append(text)
            if len(texts) > 100:
                problems.append("%s: %d sentences do not fit the 2-digit file name" % (rid, len(texts)))
            records.append((rid, texts))
    return records, problems


def choose_records(records, limit):
    """All records in manifest order, or the first `limit` of a fixed random order (seed 0)."""
    if limit is None:
        return records
    order = list(records)
    random.Random(0).shuffle(order)
    return order[:limit]


# ---------------------------------------------------------------------------
# State files
# ---------------------------------------------------------------------------
def load_pairs(path):
    """Latest line per sentence, older lines of the same sentence, and whether the file needs rewriting."""
    latest, superseded, bad = {}, [], 0
    if not path.exists():
        return latest, superseded, False
    raw = path.read_bytes()
    for line in raw.decode("utf-8", errors="replace").split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            key = (entry["record_id"], int(entry["sentence"]))
        except (ValueError, KeyError, TypeError):
            bad += 1                # a line cut short by a crash
            continue
        if key in latest:
            superseded.append(latest.pop(key))
        latest[key] = entry
    dirty = bool(bad or superseded or (raw and not raw.endswith(b"\n")))
    return latest, superseded, dirty


def rewrite_pairs(out, latest, superseded):
    """Keep one line per sentence in pairs.jsonl; move replaced lines to pairs_superseded.jsonl."""
    if superseded:
        with open(out / SUPERSEDED, "a", encoding="utf-8", newline="\n") as f:
            for entry in superseded:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    tmp = out / (PAIRS + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for entry in latest.values():
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, out / PAIRS)


def load_jsonl(path):
    rows = []
    if path.exists():
        with open(path, encoding="utf-8", errors="replace") as f:
            for line in f:
                try:
                    rows.append(json.loads(line))
                except ValueError:
                    pass
    return rows


def load_flags(path):
    rows = {}
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                try:
                    rows[(row["record_id"], int(row["sentence"]))] = row
                except (KeyError, ValueError, TypeError):
                    pass
    return rows


def write_flags(path, rows):
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FLAG_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for key in sorted(rows):
            w.writerow(rows[key])
    os.replace(tmp, path)


def current_flags(out, pairs):
    """Rows of flags.csv that still describe the WAV named in pairs.jsonl."""
    return {k: r for k, r in load_flags(out / FLAGS).items()
            if k in pairs and pairs[k].get("sha256") == r.get("sha256")}


# ---------------------------------------------------------------------------
# Clip checks
# ---------------------------------------------------------------------------
def inspect_wav(data, text):
    """Measure a clip and return (seconds, flags, measurements). Never edits the audio."""
    expected = SECONDS_PER_CHAR * len(text)
    info = {"chars": len(text), "expected_seconds": round(expected, 3)}
    try:
        with wave.open(io.BytesIO(data), "rb") as w:
            rate, channels, width = w.getframerate(), w.getnchannels(), w.getsampwidth()
            frames = w.readframes(w.getnframes())
    except Exception as exc:        # not a readable PCM WAV
        info["error"] = "%s: %s" % (type(exc).__name__, exc)
        return None, ["wav_unreadable"], info

    flags = []
    count = len(frames) // (channels * width) if channels and width else 0
    seconds = count / rate if rate else 0.0
    info.update(sample_rate=rate, channels=channels, bits=width * 8, seconds=round(seconds, 3))
    if (rate, channels, width) != (BULBUL["speech_sample_rate"], 1, 2):
        flags.append("format")

    ratio = seconds / expected if expected else 0.0
    info["ratio"] = round(ratio, 3)
    if ratio < SHORT_RATIO:
        flags.append("short")
    elif ratio > LONG_RATIO:
        flags.append("long")

    if width == 2 and count:
        samples = array.array("h")
        samples.frombytes(frames[:count * channels * 2])
        if sys.byteorder == "big":
            samples.byteswap()
        if channels > 1:
            samples = samples[::channels]
        peak = max(max(samples), -min(samples))
        threshold = max(1.0, SILENCE_REL * peak)
        hop = max(1, rate // 100)

        def loud(start):
            frame = samples[start:start + hop]
            return max(frame) >= threshold or -min(frame) >= threshold

        if peak == 0:
            lead = trail = seconds
        else:
            n = len(samples)
            first = next((i for i in range(0, n, hop) if loud(i)), n)
            last = next((i for i in range((n - 1) // hop * hop, -1, -hop) if loud(i)), 0)
            lead = first / rate
            trail = max(0.0, (n - min(n, last + hop)) / rate)
        info["lead_silence"] = round(lead, 3)
        info["trail_silence"] = round(trail, 3)
        if lead > MAX_EDGE_SILENCE:
            flags.append("lead_silence")
        if trail > MAX_EDGE_SILENCE:
            flags.append("trail_silence")
    return seconds, flags, info


# ---------------------------------------------------------------------------
# Requests
# ---------------------------------------------------------------------------
class Pacer:
    """Hands out evenly spaced start times so no 60 s window holds more than `rpm` requests."""

    def __init__(self, rpm):
        self.interval = 60.0 / (rpm * 0.97)      # 3% under the limit
        self.lock = threading.Lock()
        self.next_slot = time.monotonic()
        self.hold_until = 0.0

    def wait(self, stop):
        """Sleep until this thread's turn. False if the run was stopped meanwhile."""
        while True:
            with self.lock:
                slot = max(self.next_slot, time.monotonic(), self.hold_until)
                self.next_slot = slot + self.interval
            while True:
                if stop.is_set():
                    return False
                delay = slot - time.monotonic()
                if delay <= 0:
                    break
                time.sleep(min(delay, 0.25))
            with self.lock:
                now = time.monotonic()
                if now >= self.hold_until and now - slot <= max(self.interval, 0.05):
                    return True
            # a hold started while this thread was waiting, or it woke up late (the computer stalled
            # or slept): take a new turn, so that late threads never fire together in a burst

    def hold(self, seconds):
        """Nobody starts a new request for `seconds` (used after a 429)."""
        with self.lock:
            self.hold_until = max(self.hold_until, time.monotonic() + seconds)


def post(url, key, payload, timeout):
    request = urllib.request.Request(url, data=payload, method="POST", headers={
        "api-subscription-key": key,
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.headers, response.read()
    except urllib.error.HTTPError as err:
        try:
            body = err.read()
        except Exception:
            body = b""
        return err.code, err.headers, body


def error_text(body):
    """(error code, short message) from an API error body."""
    text = body.decode("utf-8", errors="replace").strip()
    code = ""
    try:
        err = json.loads(text).get("error") or {}
        code = str(err.get("code") or "")
        text = str(err.get("message") or text)
    except (ValueError, AttributeError):
        pass
    return code, " ".join(text.split())[:500]


def retry_after_seconds(headers):
    value = headers.get("Retry-After") if headers is not None else None
    if not value:
        return None
    value = value.strip()
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
        if when.tzinfo is None:
            when = when.replace(tzinfo=datetime.timezone.utc)
        return max(0.0, (when - datetime.datetime.now(datetime.timezone.utc)).total_seconds())
    except (TypeError, ValueError):
        return None


class Fatal(Exception):
    """Stops the whole run (out of credits, key rejected)."""


class Run:
    def __init__(self, args, out, key, pairs, flag_rows, total, already_done):
        self.args, self.out, self.key = args, out, key
        self.pairs, self.flag_rows = pairs, flag_rows
        self.superseded = []
        self.total, self.already_done = total, already_done
        self.pacer = Pacer(args.rpm)
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.fatal = None
        self.ok = self.failed = self.flagged = self.requests = self.got_429 = 0
        self.audio_seconds = self.chars = 0
        self.consecutive_failures = 0
        self.last_429_note = -1e9
        self.started = time.monotonic()
        self.pairs_file = open(out / PAIRS, "a", encoding="utf-8", newline="\n")
        self.failures_file = open(out / FAILURES, "a", encoding="utf-8", newline="\n")
        new_flags = not (out / FLAGS).exists() or (out / FLAGS).stat().st_size == 0
        self.flags_file = open(out / FLAGS, "a", encoding="utf-8", newline="")
        self.flags_writer = csv.DictWriter(self.flags_file, fieldnames=FLAG_COLUMNS, extrasaction="ignore")
        if new_flags:
            self.flags_writer.writeheader()
            self.flags_file.flush()

    def close(self):
        for f in (self.pairs_file, self.failures_file, self.flags_file):
            f.close()

    # -- one sentence -------------------------------------------------------
    def synthesize(self, text):
        """Return (wav bytes, request id, attempts) or raise Fatal / RuntimeError."""
        body = {"text": text}
        body.update(BULBUL)
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        tries = limited = attempts = 0
        while True:
            if not self.pacer.wait(self.stop):
                raise InterruptedError()
            attempts += 1
            with self.lock:
                self.requests += 1
            try:
                status, headers, raw = post(self.args.api_url, self.key, payload, self.args.timeout)
                problem = None
            except (OSError, http.client.HTTPException) as exc:   # timeout, DNS, dropped connection
                status, headers, raw = None, None, b""
                problem = "%s: %s" % (type(exc).__name__, exc)

            if status == 200:
                try:
                    reply = json.loads(raw)
                    wav = base64.b64decode(reply["audios"][0])
                    if not wav:
                        raise ValueError("empty audio")
                    return wav, reply.get("request_id"), attempts
                except Exception as exc:
                    problem = "bad response body (%s: %s)" % (type(exc).__name__, exc)
            elif status is not None:
                code, message = error_text(raw)
                problem = "HTTP %d %s %s" % (status, code, message)
                if status == 402 or code == "insufficient_quota_error":
                    raise Fatal("OUT OF CREDITS (HTTP %d): the Sarvam account has no credits left. "
                                "Top up, then run the same command again to resume. [%s]" % (status, message))
                if status in (401, 403):
                    raise Fatal("API KEY REJECTED (HTTP %d): the key is wrong, expired or not allowed "
                                "to use text-to-speech. Check %s and run again. [%s]" % (status, KEY_ENV, message))
                if status == 429:
                    limited += 1
                    if limited > MAX_429:
                        raise RuntimeError("rate limited %d times in a row; last: %s" % (limited, problem))
                    wait = retry_after_seconds(headers)
                    given = wait is not None
                    if wait is None:
                        wait = min(60.0, 5.0 * 2 ** (limited - 1))
                    wait = min(wait, RETRY_AFTER_CAP)
                    self.pacer.hold(wait)
                    with self.lock:
                        self.got_429 += 1
                        if time.monotonic() - self.last_429_note > 30:
                            self.last_429_note = time.monotonic()
                            say("[%s] rate limit reply (429): pausing %.0f s (%s). If this keeps happening, "
                                "the account limit is lower than --rpm %g." % (
                                    clock(), wait, "Retry-After" if given else "no Retry-After, backing off",
                                    self.args.rpm))
                    continue
                if status < 500 and status != 408:
                    raise RuntimeError(problem)             # 400, 404, 422 ...: retrying will not help

            tries += 1
            if tries >= MAX_TRIES:
                raise RuntimeError("gave up after %d tries; last: %s" % (tries, problem))
            delay = self.args.backoff_base * 2 ** (tries - 1) * (1 + 0.25 * random.random())
            if self.stop.wait(delay):
                raise InterruptedError()

    def handle(self, task):
        record_id, index, text = task
        key = (record_id, index)
        rel = audio_rel(record_id, index)
        try:
            wav, request_id, attempts = self.synthesize(text)
        except InterruptedError:
            return
        except Fatal as exc:
            with self.lock:
                if self.fatal is None:
                    self.fatal = str(exc)
            self.stop.set()
            return
        except RuntimeError as exc:
            with self.lock:
                self.failures_file.write(json.dumps({
                    "record_id": record_id, "sentence": index, "target_text": text,
                    "error": str(exc), "created": utc_now()}, ensure_ascii=False) + "\n")
                self.failures_file.flush()
                self.failed += 1
                self.consecutive_failures += 1
                if self.consecutive_failures >= self.args.max_consecutive_failures and self.fatal is None:
                    self.fatal = ("%d sentences failed in a row, so the run was stopped (network down or an "
                                  "API problem?). Last error: %s" % (self.consecutive_failures, exc))
                    self.stop.set()
                self.progress()
            return

        # Save the bytes exactly as received: temp file first, then rename.
        path = self.out / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        with open(tmp, "wb") as f:
            f.write(wav)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)

        digest = hashlib.sha256(wav).hexdigest()
        seconds, flags, info = inspect_wav(wav, text)
        entry = {
            "record_id": record_id, "sentence": index, "target_text": text,
            "bulbul": dict(BULBUL),
            "audio": rel,
            "seconds": None if seconds is None else round(seconds, 3),
            "sha256": digest, "request_id": request_id, "created": utc_now(),
        }
        with self.lock:
            self.pairs_file.write(json.dumps(entry, ensure_ascii=False) + "\n")
            self.pairs_file.flush()
            os.fsync(self.pairs_file.fileno())
            if key in self.pairs:
                self.superseded.append(self.pairs.pop(key))
            self.pairs[key] = entry
            self.flag_rows.pop(key, None)
            if flags:
                row = dict(info, record_id=record_id, sentence=index, audio=rel,
                           flags=";".join(flags), sha256=digest)
                self.flag_rows[key] = row
                self.flags_writer.writerow(row)
                self.flags_file.flush()
                self.flagged += 1
            self.ok += 1
            self.chars += len(text)
            self.audio_seconds += seconds or 0.0
            self.consecutive_failures = 0
            self.progress()

    def progress(self, force=False):
        """Called with the lock held."""
        finished = self.ok + self.failed
        if not force and finished % 100 and finished != 10:
            return
        elapsed = max(1e-6, time.monotonic() - self.started)
        per_min = finished / elapsed * 60
        left = self.total - self.already_done - finished
        eta = hms(left / per_min * 60) if per_min > 0 else "?"
        done = self.already_done + self.ok
        say("[%s] %s/%s done (%.1f%%) | %.1f/min | about %s left | failed %d | flagged %d | 429s %d | "
            "%.2f h of audio this run" % (clock(), format(done, ","), format(self.total, ","),
                                          100.0 * done / max(1, self.total), per_min, eta, self.failed,
                                          self.flagged, self.got_429, self.audio_seconds / 3600))

    def worker(self, tasks):
        while not self.stop.is_set():
            try:
                task = tasks.get_nowait()
            except queue.Empty:
                return
            try:
                self.handle(task)
            except Exception as exc:                          # disk full and the like: stop cleanly
                with self.lock:
                    if self.fatal is None:
                        self.fatal = "unexpected error on %s s%02d: %s: %s" % (
                            task[0], task[1], type(exc).__name__, exc)
                self.stop.set()


# ---------------------------------------------------------------------------
# Reports
# ---------------------------------------------------------------------------
def build_summary(args, out, scope_label, tasks, pairs):
    keys = [(r, i) for r, i, _ in tasks]
    in_scope = set(keys)
    done = [pairs[k] for k in keys if k in pairs]
    failed = {(f.get("record_id"), f.get("sentence")) for f in load_jsonl(out / FAILURES)}
    failed = {k for k in failed if k in in_scope and k not in pairs}
    flags = {k: r for k, r in current_flags(out, pairs).items() if k in in_scope}
    by_flag = {}
    for row in flags.values():
        for name in row.get("flags", "").split(";"):
            by_flag[name] = by_flag.get(name, 0) + 1
    seconds = sum(e.get("seconds") or 0.0 for e in done)
    chars = sum(len(e["target_text"]) for e in done)
    redone = sum(len(e.get("target_text", "")) for e in load_jsonl(out / SUPERSEDED)
                 if (e.get("record_id"), e.get("sentence")) in in_scope)
    lines = [
        "Bulbul TTS summary (%s)" % utc_now(),
        "scope:               %s" % scope_label,
        "manifest:            %s" % args.manifest,
        "manifest sha256:     %s" % sha256_file(args.manifest),
        "settings:            %s" % json.dumps(BULBUL),
        "sentences in scope:  %s" % format(len(keys), ","),
        "done:                %s" % format(len(done), ","),
        "failed:              %s   (failures.jsonl)" % format(len(failed), ","),
        "not attempted yet:   %s" % format(len(keys) - len(done) - len(failed), ","),
        "flagged:             %s   (flags.csv)%s" % (format(len(flags), ","), "".join(
            "  %s %d" % (n, c) for n, c in sorted(by_flag.items()))),
        "audio:               %.2f hours (%s seconds)" % (seconds / 3600, format(round(seconds), ",")),
        "characters billed:   %s for the finished clips%s" % (format(chars, ","), (
            " + %s for clips synthesized again" % format(redone, ",")) if redone else ""),
        "estimated cost:      about Rs %s before tax (at Rs %.0f per 10,000 characters)" % (
            format(round((chars + redone) * RUPEES_PER_1000_CHARS / 1000), ","), RUPEES_PER_1000_CHARS * 10),
    ]
    return "\n".join(lines), len(failed), len(keys) - len(done) - len(failed)


def copy_listen_sample(out, tasks, pairs, count, seed):
    done = [pairs[(r, i)] for r, i, _ in tasks if (r, i) in pairs]
    if not done:
        say("Nothing finished in this scope yet, so there is nothing to listen to.")
        return
    picks = random.Random(seed).sample(done, min(count, len(done)))
    folder = out / "listen"
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("[0-9][0-9]_*_en.wav"):               # copies made by an earlier --listen
        old.unlink()
    lines = []
    for n, entry in enumerate(picks, 1):
        name = "%02d_%s_s%02d_en.wav" % (n, entry["record_id"], entry["sentence"])
        shutil.copyfile(out / entry["audio"], folder / name)
        lines.append("%s  (%.2f s)\n    %s\n" % (name, entry.get("seconds") or 0.0, entry["target_text"]))
    (folder / "listen.txt").write_text("\n".join(lines), encoding="utf-8")
    say("Copied %d random clips to %s" % (len(picks), folder))
    say("Their texts are in %s" % (folder / "listen.txt"))


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Synthesize en_text of every sentence with Sarvam Bulbul "
                                            "(bulbul:v3, shubh, en-IN, 24 kHz).")
    p.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST,
                   help="translated manifest (default: %(default)s)")
    p.add_argument("--out", type=Path, default=DEFAULT_OUT, help="output folder (default: %(default)s)")
    p.add_argument("--rpm", type=float, default=60,
                   help="account limit in requests per minute (default 60, pay-as-you-go)")
    p.add_argument("--workers", type=int, default=None, help="worker threads (default: rpm/10, 4 to 32)")
    p.add_argument("--limit-records", type=int, default=None, metavar="N",
                   help="only the first N records of a fixed random order (seed 0); for the pilot")
    p.add_argument("--timeout", type=float, default=120, help="seconds to wait for one response (default 120)")
    p.add_argument("--dry-run", action="store_true", help="count what would be done and stop; no key, no requests")
    p.add_argument("--summary", action="store_true", help="print the summary for this scope and stop")
    p.add_argument("--listen", type=int, default=None, metavar="N",
                   help="copy N random finished clips of this scope to <out>/listen/ and stop")
    p.add_argument("--listen-seed", type=int, default=0, help="which random clips --listen picks (default 0)")
    p.add_argument("--allow-redo", action="store_true",
                   help="synthesize again (and pay again for) finished sentences whose text changed "
                        "or whose WAV is missing or altered")
    p.add_argument("--max-consecutive-failures", type=int, default=25,
                   help="stop the run after this many failed sentences in a row (default 25)")
    p.add_argument("--api-url", default=API_URL, help="only for testing against the local mock server")
    p.add_argument("--backoff-base", type=float, default=2.0, help=argparse.SUPPRESS)
    args = p.parse_args(argv)
    if args.rpm <= 0:
        p.error("--rpm must be positive")
    if args.workers is None:
        args.workers = int(min(32, max(4, args.rpm // 10)))
    if args.limit_records is not None and args.limit_records < 1:
        p.error("--limit-records must be at least 1")
    return args


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="backslashreplace")
        except Exception:
            pass
    args = parse_args(argv)
    out = args.out.resolve()
    mock = args.api_url != API_URL

    if not args.manifest.is_file():
        say("Manifest not found: %s" % args.manifest)
        return EXIT_PREFLIGHT
    say("Reading %s ..." % args.manifest)
    records, problems = load_manifest(args.manifest)
    if problems:
        say("The manifest has %d problem(s); nothing was sent:" % len(problems))
        for line in problems[:20]:
            say("  " + line)
        return EXIT_PREFLIGHT
    chosen = choose_records(records, args.limit_records)
    tasks = [(rid, i, text) for rid, texts in chosen for i, text in enumerate(texts)]
    scope_label = ("all %s records" % format(len(records), ",") if args.limit_records is None else
                   "first %s of %s records in the fixed random order (seed 0)"
                   % (format(len(chosen), ","), format(len(records), ",")))
    say("Scope: %s = %s sentences, %s characters"
        % (scope_label, format(len(tasks), ","), format(sum(len(t[2]) for t in tasks), ",")))

    out.mkdir(parents=True, exist_ok=True)
    pairs, superseded, dirty = load_pairs(out / PAIRS)

    if args.listen is not None:
        copy_listen_sample(out, tasks, pairs, args.listen, args.listen_seed)
        return EXIT_OK
    if args.summary:
        text, _, _ = build_summary(args, out, scope_label, tasks, pairs)
        say("\n" + text)
        return EXIT_OK

    # What is already finished? A sentence is skipped only if its line in pairs.jsonl has the same
    # text and settings and its WAV is on disk with the recorded sha256.
    todo, changed, broken, done = [], [], [], 0
    have = [t for t in tasks if (t[0], t[1]) in pairs]
    if have:
        say("Checking %s finished clips against their sha256 ..." % format(len(have), ","))
    for n, task in enumerate(tasks):
        entry = pairs.get((task[0], task[1]))
        if entry is None:
            todo.append(task)
        elif entry.get("target_text") != task[2] or entry.get("bulbul") != BULBUL:
            changed.append(task)
        else:
            path = out / entry.get("audio", "")
            if path.is_file() and sha256_file(path) == entry.get("sha256"):
                done += 1
            else:
                broken.append(task)
    if changed or broken:
        say("%d finished sentence(s) have a different text or settings in pairs.jsonl than in this "
            "manifest, and %d have a missing or altered WAV." % (len(changed), len(broken)))
        for rid, i, _ in (changed + broken)[:10]:
            say("  %s s%02d" % (rid, i))
        if not args.allow_redo:
            say("Nothing was sent. If this is the wrong --manifest or --out, fix that. To synthesize "
                "these again (they are billed again), add --allow-redo.")
            return EXIT_PREFLIGHT
        redo = set((t[0], t[1]) for t in changed + broken)
        todo = [t for t in tasks if (t[0], t[1]) in redo or (t[0], t[1]) not in pairs]

    chars_todo = sum(len(t[2]) for t in todo)
    need = chars_todo * SECONDS_PER_CHAR * BYTES_PER_SECOND * 1.15 + 200e6
    free = shutil.disk_usage(out).free
    minutes = len(todo) / (args.rpm * 0.97)
    say("Already done: %s. To do: %s sentences, %s characters." % (
        format(done, ","), format(len(todo), ","), format(chars_todo, ",")))
    say("Estimate: about Rs %s before tax, %s at %g requests/min, %.2f h of audio, %.1f GB "
        "(free on this disk: %.1f GB)." % (format(round(chars_todo * RUPEES_PER_1000_CHARS / 1000), ","),
                                           hms(minutes * 60), args.rpm, chars_todo * SECONDS_PER_CHAR / 3600,
                                           need / 1e9, free / 1e9))
    if args.dry_run:
        say("Dry run: nothing was sent.")
        return EXIT_OK
    if free < need:
        say("Not enough free disk space for this run. Free some space or use --out on another disk.")
        return EXIT_PREFLIGHT
    if not todo:
        text, failed, _ = build_summary(args, out, scope_label, tasks, pairs)
        say("\nNothing left to do.\n" + text)
        return EXIT_OK

    key = os.environ.get(KEY_ENV, "").strip()
    if not key:
        try:
            key = getpass.getpass("Sarvam API key (hidden; or set %s): " % KEY_ENV).strip()
        except (EOFError, KeyboardInterrupt):
            key = ""
    if not key:
        say("No API key given.")
        return EXIT_PREFLIGHT

    if dirty:
        rewrite_pairs(out, pairs, superseded)
    for leftover in (out / "audio").glob("*/*.tmp"):          # half-written files of a crashed run
        leftover.unlink()

    flag_rows = current_flags(out, pairs)
    run = Run(args, out, key, pairs, flag_rows, total=len(tasks), already_done=done)
    say("%s: %d workers, %g requests/min (one every %.2f s)%s. Ctrl+C stops cleanly; "
        "run the same command to resume." % ("MOCK SERVER " + args.api_url if mock else "Sarvam API",
                                             args.workers, args.rpm, run.pacer.interval,
                                             "" if not mock else " [no real API calls]"))
    pending = queue.Queue()
    for task in todo:
        pending.put(task)
    threads = [threading.Thread(target=run.worker, args=(pending,), daemon=True) for _ in range(args.workers)]
    interrupted = False
    for t in threads:
        t.start()
    try:
        while any(t.is_alive() for t in threads):
            time.sleep(0.2)
    except KeyboardInterrupt:
        interrupted = True
        say("\nStopping after the requests already in flight ...")
        run.stop.set()
    for t in threads:
        t.join(timeout=args.timeout + 5)
    with run.lock:
        run.progress(force=True)
    run.close()

    if run.superseded:
        rewrite_pairs(out, run.pairs, run.superseded)
    write_flags(out / FLAGS, run.flag_rows)

    text, failed, not_attempted = build_summary(args, out, scope_label, tasks, run.pairs)
    text += "\nthis run:            %d synthesized, %d failed, %d requests, %d rate-limit replies, %s" % (
        run.ok, run.failed, run.requests, run.got_429, hms(time.monotonic() - run.started))
    (out / SUMMARY).write_text(text + "\n", encoding="utf-8")
    say("\n" + text)
    if run.fatal:
        say("\n" + "!" * 78 + "\nRUN STOPPED: " + run.fatal + "\n" + "!" * 78)
        return EXIT_STOPPED
    if interrupted:
        say("\nInterrupted. Run the same command again to resume.")
        return EXIT_INTERRUPTED
    if failed:
        say("\n%d sentence(s) failed; running the same command again retries them." % failed)
        return EXIT_SOME_FAILED
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
