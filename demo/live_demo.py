"""Live demo client: streams Hindi into the running speech-to-speech server and plays its English.

The model runs on a GPU, inside the submitted image, unchanged. This program is only the
caller's side, the same protocol as the evaluation (problem statement 5.1):

    session_start -> Hindi PCM in 80 ms frames, in real time -> input_end -> silence until
    session_complete; the server sends English PCM frames back as soon as each exists.

Two inputs:
    a clip      a Hindi WAV from the clip folder, streamed at real-time pace (no microphone involved)
    the mic     the laptop microphone, live, until Stop is pressed

The English is played as it arrives, on the output device chosen with --out (the judges' earphones).
It must never come out of the laptop speakers while the mic is open: the mic would hear it and the
model would get its own English back as input. "Hear the Hindi" plays a clip on the laptop only, so
the judges can hear the speaker first; nothing is sent to the model then.

Every session is saved under runs/: the Hindi sent, the English received, a stereo mix on the
playback timeline (a frame starts when it arrives or when the previous one ends, as the evaluation
plays it), and info.json with the timings. Nothing is edited afterwards.

The token of the server is read from the environment variable S2S_TEST_TOKEN, or asked for at start
(hidden). It is never written to disk or shown.

Without a server, --replay plays back saved sessions in the same window at their recorded timing.

usage:
    python live_demo.py --list-devices
    python live_demo.py --out "Headphones" [--mic-device "Microphone"] [--url ws://127.0.0.1:8000/ws]
    python live_demo.py --replay sessions     # no server, no GPU: recorded sessions
    python live_demo.py --check-only          # health of the server, then exit
"""
import argparse
import asyncio
import collections
import datetime
import getpass
import hashlib
import json
import math
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import wave

try:
    import numpy as np
    import sounddevice as sd
    import aiohttp
except ImportError as e:                                    # pragma: no cover
    sys.exit(f"missing package ({e.name}). Install once with:  python -m pip install aiohttp numpy sounddevice")

SR = 24000
FRAME = 1920                       # 80 ms
FRAME_S = FRAME / SR
SPEECH_DB = -40.0                  # a frame louder than this counts as sound (onset of Hindi / English)
HERE = os.path.dirname(os.path.abspath(__file__))


# ----------------------------------------------------------------------------------------- audio utils

def db(frame):
    x = frame.astype(np.float32) / 32768.0
    return 10.0 * math.log10(float(np.mean(x * x)) + 1e-12)


def resample(x, src, dst):
    """Linear resampling of a 1-D int16 or float array. Good enough for speech in a demo."""
    if src == dst or len(x) == 0:
        return x
    n = int(round(len(x) * dst / src))
    t = np.linspace(0.0, len(x) - 1, n)
    return np.interp(t, np.arange(len(x)), x.astype(np.float32))


def read_wav_24k(path):
    """A WAV as mono int16 at 24 kHz. Other formats are converted with ffmpeg into a temporary file."""
    try:
        with wave.open(path, "rb") as w:
            if w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getframerate() == SR:
                return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()
    except (wave.Error, EOFError):
        pass
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "clip.wav")
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(SR),
                            "-c:a", "pcm_s16le", out], capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(f"cannot read {os.path.basename(path)}: {r.stderr.strip()[:200]}")
        with wave.open(out, "rb") as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).copy()


def write_wav(path, samples, channels=1):
    with wave.open(path, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.asarray(samples, dtype=np.int16).tobytes())


def find_device(name, kind):
    """Index of the first device whose name contains `name` (case ignored) and has `kind` channels."""
    if name is None:
        return None
    if name.isdigit():
        return int(name)
    key = "max_output_channels" if kind == "output" else "max_input_channels"
    hostapi_default = sd.default.hostapi if isinstance(sd.default.hostapi, int) else 0
    found = [i for i, d in enumerate(sd.query_devices()) if name.lower() in d["name"].lower() and d[key] > 0]
    if not found:
        sys.exit(f"no {kind} device matches {name!r}; see --list-devices")
    # prefer the default host API (MME on Windows: it converts sample rates for us)
    same = [i for i in found if sd.query_devices(i)["hostapi"] == hostapi_default]
    return (same or found)[0]


def device_name(index, kind):
    if index is None:
        index = sd.default.device[1 if kind == "output" else 0]
    try:
        name = sd.query_devices(index)["name"]
        # MME cuts names at 31 characters ("Microphone Array (AMD Audio Dev"); show the full name that
        # another Windows audio API gives the same device. The device used stays the same.
        key = "max_output_channels" if kind == "output" else "max_input_channels"
        longer = [d["name"] for d in sd.query_devices()
                  if d[key] > 0 and len(d["name"]) > len(name) and d["name"].startswith(name)]
        return min(longer, key=len) if longer else name
    except Exception:
        return str(index)


# ----------------------------------------------------------------------------------------- playback

class Player:
    """Plays two FIFO channels (left, right) on one output stream.

    Frames are played back to back in arrival order; when a channel has nothing queued it plays
    silence, and the next frame starts when it arrives. A short start buffer (--buffer) absorbs network
    jitter, so a frame arriving a few milliseconds late does not leave a gap."""

    def __init__(self, device, buffer_s):
        self.device, self.buffer_s = device, buffer_s
        self.lock = threading.Lock()
        self.chan = [collections.deque(), collections.deque()]      # left, right: arrays of int16
        self.offset = [0, 0]
        self.start_at = [None, None]
        self.rate = SR
        self.stream = None
        self.level = [0.0, 0.0]

    def open(self):
        for rate in (SR, None):
            try:
                kwargs = dict(device=self.device, channels=2, dtype="float32", callback=self._callback)
                if rate is None:
                    rate = int(sd.query_devices(self.device, "output")["default_samplerate"])
                self.rate = rate
                self.stream = sd.OutputStream(samplerate=rate, **kwargs)
                self.stream.start()
                return
            except Exception as e:                       # the device does not take 24 kHz: use its own rate
                last = e
        raise RuntimeError(f"cannot open the output device: {last}")

    def close(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()

    def clear(self):
        with self.lock:
            for c in (0, 1):
                self.chan[c].clear()
                self.offset[c] = 0
                self.start_at[c] = None

    def push(self, channel, frame):
        """Queue one 24 kHz int16 frame on channel 0 (left), 1 (right) or 2 (both)."""
        data = frame.astype(np.float32) / 32768.0
        if self.rate != SR:
            data = resample(data, SR, self.rate).astype(np.float32)
        with self.lock:
            for c in ((0, 1) if channel == 2 else (channel,)):
                if self.start_at[c] is None:
                    self.start_at[c] = time.monotonic() + self.buffer_s
                self.chan[c].append(data)

    def _callback(self, out, frames, t, status):
        out.fill(0.0)
        now = time.monotonic()
        with self.lock:
            for c in (0, 1):
                if self.start_at[c] is None or now < self.start_at[c]:
                    continue
                i = 0
                q = self.chan[c]
                while i < frames and q:
                    head = q[0]
                    take = min(frames - i, len(head) - self.offset[c])
                    out[i:i + take, c] = head[self.offset[c]:self.offset[c] + take]
                    i += take
                    self.offset[c] += take
                    if self.offset[c] >= len(head):
                        q.popleft()
                        self.offset[c] = 0
                if i:
                    self.level[c] = float(np.sqrt(np.mean(out[:i, c] ** 2)))


# ----------------------------------------------------------------------------------------- sources

class ClipSource:
    """A Hindi clip, cut into 80 ms frames, sent at real-time pace."""

    def __init__(self, path):
        self.path = path
        self.name = os.path.basename(path)
        self.samples = read_wav_24k(path)
        self.valid = len(self.samples)
        pad = (-len(self.samples)) % FRAME
        padded = np.concatenate([self.samples, np.zeros(pad, dtype=np.int16)])
        self.frames = [padded[i:i + FRAME] for i in range(0, len(padded), FRAME)]
        self.sha256 = hashlib.sha256(open(path, "rb").read()).hexdigest()

    async def frames_in_real_time(self, stop):
        t0 = time.monotonic()
        for k, f in enumerate(self.frames):
            if stop.is_set():
                return
            delay = t0 + k * FRAME_S - time.monotonic()
            if delay > 0:
                await asyncio.sleep(delay)
            yield f


class MicInput:
    """The microphone, opened once when the window opens and kept running.

    A freshly opened Windows input stream gives about 1 s of zeros before real sound, and connecting
    to the server takes a moment too; with the stream already running, a session gets sound from
    the moment Space is pressed (and PREROLL before it). Only the last KEEP seconds are held in
    memory while no session is reading; nothing is written anywhere unless a session runs."""
    KEEP = 3.0

    def __init__(self, device):
        self.device = device
        self.lock = threading.Lock()
        self.chunks = collections.deque()          # (index of the first sample, int16 samples at 24 kHz)
        self.total = 0
        self.hold_from = None                      # a session is reading from this sample on
        self.stream = None
        self.error = None

    def open(self):
        try:
            try:
                self.stream = sd.InputStream(device=self.device, channels=1, samplerate=SR, dtype="int16",
                                             blocksize=FRAME, callback=self._cb(SR))
            except Exception:
                rate = int(sd.query_devices(self.device, "input")["default_samplerate"])
                self.stream = sd.InputStream(device=self.device, channels=1, samplerate=rate, dtype="int16",
                                             blocksize=int(round(FRAME * rate / SR)), callback=self._cb(rate))
            self.stream.start()
        except Exception as e:
            self.stream, self.error = None, f"{type(e).__name__}: {e}"

    def _cb(self, rate):
        def cb(indata, frames, t, status):
            x = indata[:, 0].copy()
            if rate != SR:
                x = np.clip(np.round(resample(x, rate, SR)), -32768, 32767).astype(np.int16)
            with self.lock:
                self.chunks.append((self.total, x))
                self.total += len(x)
                keep_from = self.hold_from if self.hold_from is not None else self.total - int(self.KEEP * SR)
                while self.chunks and self.chunks[0][0] + len(self.chunks[0][1]) <= keep_from:
                    self.chunks.popleft()
        return cb

    def mark(self, preroll):
        """Start holding sound for a session, from preroll seconds ago. Returns the sample index."""
        with self.lock:
            oldest = self.chunks[0][0] if self.chunks else self.total
            self.hold_from = max(oldest, self.total - int(preroll * SR))
            return self.hold_from

    def read(self, pos):
        """The samples from pos up to now, and the new position."""
        with self.lock:
            parts = [x[max(0, pos - start):] for start, x in self.chunks if start + len(x) > pos]
            total = self.total
        return (np.concatenate(parts) if parts else np.zeros(0, dtype=np.int16)), total

    def release(self):
        with self.lock:
            self.hold_from = None

    def close(self):
        if self.stream is not None:
            self.stream.stop()
            self.stream.close()
            self.stream = None


class MicSource:
    """One session's live microphone: 80 ms frames from the moment it was made (Space) until stop.
    What was said while the connection opened is sent as soon as it is open, then real time."""
    PREROLL = 0.3

    def __init__(self, mic):
        self.mic = mic
        self.name = "microphone (live)"
        self.valid = 0
        self.sha256 = None
        self.pos = mic.mark(self.PREROLL)
        self.t_start = time.monotonic() - self.PREROLL     # when its first sample was heard

    def frame_time(self, k):
        return self.t_start + k * FRAME_S

    async def frames_in_real_time(self, stop):
        pending = np.zeros(0, dtype=np.int16)
        try:
            while not stop.is_set():
                data, self.pos = self.mic.read(self.pos)
                if len(data):
                    pending = np.concatenate([pending, data])
                while len(pending) >= FRAME:
                    f, pending = pending[:FRAME], pending[FRAME:]
                    self.valid += FRAME
                    yield f
                await asyncio.sleep(0.02)
        finally:
            self.mic.release()


# ----------------------------------------------------------------------------------------- one session

async def run_session(url, token, source, player, ear_mode, events, stop):
    """Streams one source, plays the English, and returns the record of the session."""
    sid = "demo-" + datetime.datetime.now().strftime("%H%M%S")
    q = urllib.parse.urlencode({"token": token}) if token else ""
    full = url + ("?" + q if q else "")
    hindi, english = [], []                    # (time sent / arrived, frame)
    text = []                                  # (time arrived, English frame number, piece): demo server only
    t0 = None
    input_end_at = complete_at = None
    done = asyncio.Event()

    def ev(kind, **kw):
        events.put((kind, kw))

    asked_at = time.monotonic()
    connected_at = None
    timeout = aiohttp.ClientTimeout(total=None, sock_connect=10)
    async with aiohttp.ClientSession(timeout=timeout) as http:
        async with http.ws_connect(full, max_msg_size=8 * 1024 * 1024, autoping=True, heartbeat=None,
                                   compress=0) as ws:
            await ws.send_str(json.dumps({"type": "session_start", "session_id": sid, "sample_rate": SR,
                                          "encoding": "pcm_s16le", "source_language": "hi",
                                          "target_language": "en"}))
            connected_at = time.monotonic()
            ev("connected", sid=sid)

            async def receive():
                nonlocal complete_at
                async for msg in ws:
                    now = time.monotonic()
                    if msg.type == aiohttp.WSMsgType.BINARY:
                        f = np.frombuffer(msg.data, dtype=np.int16)
                        english.append((now, f))
                        player.push(1 if ear_mode == "split" else 2, f)
                        ev("english", t=now - t0 if t0 else 0.0, db=db(f), n=len(english))
                    elif msg.type == aiohttp.WSMsgType.TEXT:
                        try:
                            m = json.loads(msg.data)
                        except ValueError:
                            continue
                        if m.get("type") == "session_complete":
                            complete_at = now
                            done.set()
                            return
                        if m.get("type") == "text" and isinstance(m.get("text"), str):
                            text.append((now, m.get("frame"), m["text"]))
                            ev("text", t=now - t0 if t0 else 0.0, text=m["text"])
                    elif msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                        break
                done.set()

            recv_task = asyncio.create_task(receive())
            try:
                heard = getattr(source, "frame_time", None)      # the mic: when each frame was heard
                if heard is not None:
                    t0 = source.t_start
                async for f in source.frames_in_real_time(stop):
                    now = time.monotonic()
                    if t0 is None:
                        t0 = now
                    await ws.send_bytes(f.tobytes())
                    at = heard(len(hindi)) if heard is not None else now
                    hindi.append((at, f))
                    if ear_mode == "split":
                        player.push(0, f)
                    ev("hindi", t=at - t0, db=db(f), n=len(hindi))
                    if done.is_set():
                        break
                input_end_at = time.monotonic()
                if t0 is None:
                    t0 = input_end_at
                # a clip stopped early (Esc) has sent fewer samples than it holds
                valid = min(int(source.valid), len(hindi) * FRAME)
                await ws.send_str(json.dumps({"type": "input_end", "session_id": sid, "valid_samples": valid}))
                ev("input_end", t=input_end_at - t0)
                silence = np.zeros(FRAME, dtype=np.int16).tobytes()
                k = 0
                while not done.is_set() and time.monotonic() - input_end_at < 35.0:
                    if not ws.closed:
                        await ws.send_bytes(silence)
                    k += 1
                    delay = input_end_at + k * FRAME_S - time.monotonic()
                    try:
                        await asyncio.wait_for(done.wait(), max(delay, 0.0))
                    except asyncio.TimeoutError:
                        pass
            finally:
                try:
                    await asyncio.wait_for(recv_task, 5.0)
                except (asyncio.TimeoutError, Exception):
                    recv_task.cancel()
                if not ws.closed:
                    await ws.close()
    return dict(sid=sid, t0=t0, hindi=hindi, english=english, text=text, input_end_at=input_end_at,
                complete_at=complete_at, connect_s=(connected_at - asked_at) if connected_at else None)


def onset(frames):
    """Index of the first frame of sound, or None.

    The threshold adapts to the recording: 12 dB above its quiet floor (10th percentile of the frame
    levels) but at least 6 dB below its median level, and never below SPEECH_DB, so room noise or a
    noisy phone line does not count as speech, and a recording that is mostly loud still has an onset."""
    if not frames:
        return None
    levels = [db(f) for f in frames]
    floor, median = float(np.percentile(levels, 10)), float(np.median(levels))
    threshold = max(SPEECH_DB, min(floor + 12.0, median - 6.0))
    for i, d in enumerate(levels):
        if d > threshold:
            return i
    return None


def save_session(rec, source, args, out_device):
    """Writes the session to runs/<time>_<name>/ and returns (folder, summary dict)."""
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    label = os.path.splitext(source.name)[0] if isinstance(source, ClipSource) else "mic"
    folder = os.path.join(args.runs, f"{stamp}_{label}")
    os.makedirs(folder, exist_ok=True)
    t0 = rec["t0"]
    hin = [f for _, f in rec["hindi"]]
    eng = [f for _, f in rec["english"]]
    if hin:
        write_wav(os.path.join(folder, "hindi_sent.wav"), np.concatenate(hin))
    if eng:
        write_wav(os.path.join(folder, "english_received.wav"), np.concatenate(eng))

    # playback timeline, as the evaluation builds it: a frame starts when it arrives or when the
    # previous one ends, whichever is later; the Hindi starts at the moment it was sent
    gaps, eng_start = 0, []
    end = None
    for at, f in rec["english"]:
        s = at - t0 if end is None else max(at - t0, end)
        if end is not None and at - t0 > end + 0.02:
            gaps += 1
        eng_start.append(s)
        end = s + len(f) / SR
    total = max([end or 0.0] + [(at - t0) + FRAME_S for at, _ in rec["hindi"]])
    mix = np.zeros((int(math.ceil(total * SR)) + FRAME, 2), dtype=np.int16)
    for at, f in rec["hindi"]:
        i = int(round((at - t0) * SR))
        mix[i:i + len(f), 0] = f[:len(mix) - i]
    for s, (_, f) in zip(eng_start, rec["english"]):
        i = int(round(s * SR))
        mix[i:i + len(f), 1] = f[:len(mix) - i]
    write_wav(os.path.join(folder, "mix_playback.wav"), mix.reshape(-1), channels=2)

    h_on = onset(hin)
    e_on = onset(eng)
    first_heard = eng_start[e_on] if e_on is not None else None
    summary = {
        "session_id": rec["sid"],
        "started": datetime.datetime.now().isoformat(timespec="seconds"),
        "input": source.name,
        "input_sha256": source.sha256,
        "server": args.url,                                    # the token is never stored
        "output_device": out_device,
        "ear_mode": args.ear_mode_used,
        "playback_buffer_s": args.buffer,
        "hindi_seconds": round(len(hin) * FRAME_S, 2),
        "english_frames": len(eng),
        "hindi_speech_starts_s": round(h_on * FRAME_S, 2) if h_on is not None else None,
        # on the playback timeline (what a listener hears, network included)
        "english_sound_starts_s": round(first_heard, 2) if first_heard is not None else None,
        "english_after_hindi_s": (round(first_heard - h_on * FRAME_S, 2)
                                  if first_heard is not None and h_on is not None else None),
        # on the model's own frame timeline (English frame k answers Hindi frame k), network excluded
        "english_after_hindi_model_s": (round((e_on - h_on) * FRAME_S, 2)
                                        if e_on is not None and h_on is not None else None),
        "session_complete_after_input_end_s": (round(rec["complete_at"] - rec["input_end_at"], 2)
                                               if rec["complete_at"] and rec["input_end_at"] else None),
        "session_complete_received": rec["complete_at"] is not None,
        "playback_gaps": gaps,
        "connect_s": round(rec["connect_s"], 2) if rec.get("connect_s") is not None else None,
        "text_stream_received": bool(rec["text"]),
        "english_text": "".join(p for _, _, p in rec["text"]).strip(),
    }
    if rec["text"]:
        with open(os.path.join(folder, "english_text.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(summary["english_text"] + "\n")
        with open(os.path.join(folder, "english_text_timed.tsv"), "w", encoding="utf-8", newline="\n") as f:
            f.write("arrived_s\tenglish_frame\tpiece\n")
            for at, k, piece in rec["text"]:
                f.write(f"{at - t0:.2f}\t{k}\t{piece}\n")
    with open(os.path.join(folder, "info.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return folder, summary


# ----------------------------------------------------------------------------------------- server checks

def health(url, token, timeout=5.0):
    """'ok', 'loading', 'token refused' or an error text, from GET /health."""
    p = urllib.parse.urlparse(url)
    scheme = "https" if p.scheme == "wss" else "http"
    q = "?" + urllib.parse.urlencode({"token": token}) if token else ""
    h = f"{scheme}://{p.netloc}/health{q}"
    try:
        with urllib.request.urlopen(h, timeout=timeout) as r:
            return "ok" if r.status == 200 else f"HTTP {r.status}"
    except urllib.error.HTTPError as e:
        return {401: "token refused", 503: "loading"}.get(e.code, f"HTTP {e.code}")
    except Exception as e:
        return f"unreachable ({type(e).__name__})"


# ----------------------------------------------------------------------------------------- window

def clip_title(name):
    """The clip's own file name, as in the dataset (e.g. 2_complaint_call_rec-019830.wav)."""
    return os.path.basename(name)


class App:
    """The demo window, in the slides' style: light background, Cambria headings, Calibri text, black
    and grey only, the Sarvam logo at the top right."""
    BG, INK, MUTED, RULE = "#FAFAFA", "#111111", "#6B6B6B", "#CFCFCF"
    CARD, PLOT = "#E9E9E9", "#F2F2F2"
    HINDI, ENGLISH = "#A0A0A0", "#111111"
    F_TITLE = ("Cambria", 24, "bold")
    F_BIG = ("Cambria", 30, "bold")
    F_LABEL = ("Calibri", 10, "bold")
    F_BODY = ("Calibri", 13)
    F_SMALL = ("Calibri", 11)
    F_BUTTON = ("Calibri", 13, "bold")
    INPUT = "Hindi"                              # label of the upper strip
    STRIP = 1.0                                  # scale of the two sound strips

    def __init__(self, args, token, out_dev, mic_dev):
        import tkinter as tk
        from tkinter import messagebox
        self.tk, self.messagebox = tk, messagebox
        self.args, self.token, self.out_dev, self.mic_dev = args, token, out_dev, mic_dev
        self.out_name = device_name(out_dev, "output")
        self.mic_name = device_name(mic_dev, "input")
        self.events = queue.Queue()
        self.open_audio()
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()
        self.stop = None
        self.busy = False
        self.mic_confirmed = False
        self.stopping = False            # the mic is off; the model is finishing the last words
        self.last_key = {}               # per key, for repeat protection
        self.preview = None              # a clip being played here only ("Hear the Hindi"); nothing is sent
        self.pending_ref = ""
        self.text_pieces = []
        self.reset_view()

        self.root = root = self.make_root()
        root.title("Team 2477 - live demo")
        root.configure(bg=self.BG)
        root.geometry("1280x760")
        try:
            root.state("zoomed")                 # fill the screen (Windows); F11 for full screen
        except Exception:
            pass

        # header, as on the title slide: Inter IIT logo left, title centred, Sarvam logo right
        head = tk.Frame(root, bg=self.BG)
        head.pack(fill="x", padx=36, pady=(14, 0))
        head.columnconfigure(1, weight=1)
        self.logos = []
        for col, name, size, sticky in ((0, "interiit_logo.png", 84, "w"), (2, "sarvam_logo.png", 84, "e")):
            path = os.path.join(HERE, "assets", name)
            box = tk.Frame(head, bg=self.BG, width=size, height=size)
            box.grid(row=0, column=col, sticky=sticky)
            box.grid_propagate(False)
            if os.path.exists(path):
                try:
                    img = tk.PhotoImage(file=path)
                    img = img.subsample(max(1, round(img.width() / size)))
                    self.logos.append(img)
                    tk.Label(box, image=img, bg=self.BG).place(relx=0.5, rely=0.5, anchor="center")
                except tk.TclError:
                    pass
        titles = tk.Frame(head, bg=self.BG)
        titles.grid(row=0, column=1)
        tk.Label(titles, text=args.title, font=self.F_TITLE, fg=self.INK, bg=self.BG).pack()
        if args.subtitle:
            tk.Label(titles, text=args.subtitle, font=self.F_BODY, fg=self.MUTED, bg=self.BG).pack(pady=(2, 0))
        tk.Frame(root, bg=self.RULE, height=1).pack(fill="x", padx=36, pady=(10, 0))
        self.status = tk.Label(root, text="", font=self.F_SMALL, fg=self.MUTED, bg=self.BG, anchor="w")
        self.status.pack(fill="x", padx=36, pady=(6, 0))

        body = tk.Frame(root, bg=self.BG)
        body.pack(fill="both", expand=True, padx=36, pady=(10, 12))

        # left: clips and controls
        left = tk.Frame(body, bg=self.BG)
        left.pack(side="left", fill="y")
        self.section(left, "CLIPS")
        self.clips = self.list_clips()
        self.listbox = tk.Listbox(left, height=8, width=36, takefocus=0, font=("Calibri", 12), bg="white", fg=self.INK,
                                  selectbackground=self.INK, selectforeground="white", activestyle="none",
                                  relief="flat", highlightthickness=1, highlightbackground=self.RULE,
                                  highlightcolor=self.RULE, borderwidth=0)
        for c in self.clips:
            self.listbox.insert("end", "  " + self.label_of(c))
        if self.clips:
            self.listbox.selection_set(0)
        self.listbox.pack(anchor="w", pady=(8, 4))
        self.b_open = tk.Button(left, text="Open file", command=self.open_file, font=("Calibri", 11, "bold"), relief="flat",
                  cursor="hand2", borderwidth=0, takefocus=0, bg=self.CARD, fg=self.INK, activebackground=self.RULE,
                  activeforeground=self.INK, padx=14, pady=4)
        self.b_open.pack(anchor="w", pady=(2, 12))
        self.listbox.bind("<<ListboxSelect>>", lambda e: (self.show_text(), root.focus_set()))

        self.section(left, "CONTROLS")
        dark = dict(bg=self.INK, fg="white", activebackground="#333333", activeforeground="white")
        light = dict(bg=self.CARD, fg=self.INK, activebackground=self.RULE, activeforeground=self.INK)
        bt = dict(font=self.F_BUTTON, width=26, relief="flat", cursor="hand2", borderwidth=0, pady=8, takefocus=0)
        self.b_hear = tk.Button(left, text="Play Hindi   H", command=self.hear_hindi, **light, **bt)
        self.b_hear.pack(anchor="w", pady=(8, 4))
        self.b_clip = tk.Button(left, text="Translate   Enter", command=self.translate_selected, **dark, **bt)
        self.b_clip.pack(anchor="w", pady=4)
        self.b_mic = tk.Button(left, text="Mic   Space", command=self.toggle_mic, **dark, **bt)
        self.b_mic.pack(anchor="w", pady=4)
        self.b_stop = tk.Button(left, text="Stop   Esc", command=self.stop_now, **light, **bt)
        self.b_stop.pack(anchor="w", pady=4)

        # right: timer, strips, result, text
        right = tk.Frame(body, bg=self.BG)
        right.pack(side="left", fill="both", expand=True, padx=(36, 0))
        self.section(right, "LIVE")
        top = tk.Frame(right, bg=self.BG)
        top.pack(fill="x", pady=(4, 0))
        self.timer = tk.Label(top, text="0.0 s", font=self.F_BIG, fg=self.INK, bg=self.BG)
        self.timer.pack(side="left")
        self.now_playing = tk.Label(top, text="", font=self.F_BODY, fg=self.MUTED, bg=self.BG)
        self.now_playing.pack(side="left", padx=24)
        self.canvas = tk.Canvas(right, height=round(250 * self.STRIP), bg=self.PLOT, highlightthickness=0)
        self.canvas.pack(fill="x", pady=(8, 12))
        self.result = tk.Label(right, text="", font=("Calibri", 15, "bold"), fg=self.INK, bg=self.BG,
                               justify="left", anchor="w")
        self.result.pack(fill="x")
        self.section(right, "ENGLISH TEXT")
        self.english_text = tk.Label(right, text="", font=("Calibri", 17), fg=self.INK, bg=self.BG,
                                     justify="left", anchor="w")
        self.english_text.pack(fill="x", pady=(6, 8))
        self.text = tk.Label(right, text="", font=("Nirmala UI", 14), fg=self.MUTED, bg=self.BG, justify="left",
                             anchor="w")
        self.text.pack(fill="x", pady=(4, 0))
        self.ref = tk.Label(right, text="", font=self.F_SMALL, fg=self.MUTED, bg=self.BG, justify="left", anchor="w")
        self.ref.pack(fill="x", pady=(6, 0))
        self.saved = tk.Label(right, text="", font=("Calibri", 10), fg=self.MUTED, bg=self.BG, anchor="w")
        self.saved.pack(fill="x", pady=(6, 0))
        self.right = right
        right.bind("<Configure>", lambda e: [w.config(wraplength=max(300, e.width - 10))
                                             for w in (self.result, self.english_text, self.text, self.ref)])

        for cls in ("Button", "Listbox"):
            for seq in ("<Key-space>", "<Key-Return>", "<KeyRelease-space>"):
                root.unbind_class(cls, seq)
        root.bind("<Return>", lambda e: self.key(self.translate_selected))
        root.bind("<space>", lambda e: self.key(self.toggle_mic))
        root.bind("<Escape>", lambda e: self.key(self.stop_now, debounce=False))
        root.bind("<h>", lambda e: self.key(self.hear_hindi))
        root.bind("<o>", lambda e: self.key(self.open_file))
        root.bind("<O>", lambda e: self.key(self.open_file))
        root.bind("<H>", lambda e: self.key(self.hear_hindi))
        root.bind("<F11>", lambda e: root.attributes("-fullscreen", not root.attributes("-fullscreen")))
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.show_text()
        self.refresh_health()
        root.after(40, self.tick)

    # -- the parts replay.py replaces
    def open_audio(self):
        self.player = Player(self.out_dev, self.args.buffer)
        self.player.open()
        self.mic = MicInput(self.mic_dev)        # kept open, so speech is not lost at the start
        self.mic.open()

    def make_root(self):
        return self.tk.Tk()

    def list_clips(self):
        folder = self.args.clips
        kinds = (".wav", ".flac", ".m4a", ".mp3", ".ogg", ".opus", ".aac", ".webm", ".mp4")
        return [os.path.join(folder, p) for p in sorted(os.listdir(folder))
                if p.lower().endswith(kinds)] if os.path.isdir(folder) else []

    def label_of(self, clip):
        return clip_title(clip)

    async def session(self, source, stop):
        rec = await run_session(self.args.url, self.token, source, self.player, "both", self.events, stop)
        return save_session(rec, source, self.args, self.out_name)

    def key(self, action, debounce=True):
        """A key press. A held key repeats; presses of the same key closer than 0.4 s count once."""
        now = time.monotonic()
        name = getattr(action, "__name__", str(action))
        if debounce and now - self.last_key.get(name, 0.0) < 0.4:
            return "break"
        self.last_key[name] = now
        action()
        return "break"

    def set_stop(self):
        """Asks the running session to stop (the event lives on the session's own thread)."""
        if self.stop is not None:
            self.loop.call_soon_threadsafe(self.stop.set)

    def section(self, parent, text):
        """A small bold label over a thin rule, as on the slides."""
        self.tk.Label(parent, text=text, font=self.F_LABEL, fg=self.INK, bg=self.BG).pack(anchor="w")
        self.tk.Frame(parent, bg=self.RULE, height=1).pack(fill="x", pady=(2, 0))

    # -- view state
    def reset_view(self):
        self.t_start = None
        self.t_now = 0.0
        self.h_bars, self.e_bars = [], []        # (time, dB)
        self.h_on = self.e_on = None
        self.input_end_t = None

    def selected_path(self):
        sel = self.listbox.curselection()
        return self.clips[sel[0] if sel else 0] if self.clips else None

    def show_text(self):
        hi = en = ""
        path = self.selected_path() if hasattr(self, "listbox") else None
        if path:
            stem = os.path.splitext(path)[0]
            for p, var in ((stem + ".hi.txt", "hi"), (stem + ".en.txt", "en")):
                if os.path.exists(p):
                    with open(p, encoding="utf-8") as f:
                        if var == "hi":
                            hi = f.read().strip()
                        else:
                            en = f.read().strip()
        self.text.config(text=hi)
        self.pending_ref = en
        self.ref.config(text="")

    def refresh_health(self):
        def work():
            h = health(self.args.url, self.token)
            self.events.put(("health", {"state": h}))
        threading.Thread(target=work, daemon=True).start()

    def set_status(self, state):
        mic = self.mic_name if self.mic.stream is not None else f"NOT AVAILABLE ({self.mic.error})"
        warn = ""
        if any(w in self.out_name.lower() for w in ("speaker", "realtek", "hdmi", "display")):
            warn = "     ← not earphones: plug them in, make them the Windows output and restart"
        self.status.config(text=f"server {state}     output  {self.out_name}     mic  {mic}{warn}",
                           fg="#B3261E" if warn else self.MUTED)

    # -- actions
    def load_selected(self):
        path = self.selected_path()
        if not path:
            return None
        try:
            return ClipSource(path)
        except Exception as e:
            self.messagebox.showerror("Clip", str(e))
            return None

    def open_file(self):
        """Adds any audio file (e.g. one a judge brings) to the list and selects it. Formats other than
        24 kHz mono WAV are converted with ffmpeg when read; the file itself is not changed or copied."""
        if self.busy:
            return
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            parent=self.root, title="Hindi clip", initialdir=self.args.clips,
            filetypes=[("Audio", "*.wav *.flac *.m4a *.mp3 *.ogg *.opus *.aac *.webm *.mp4"), ("All files", "*.*")])
        self.root.focus_set()
        if not path:
            return
        self.add_clip(os.path.normpath(path))

    def add_clip(self, path):
        try:
            ClipSource(path)                     # read it now, so a bad file is reported here
        except Exception as e:
            self.messagebox.showerror("Clip", str(e))
            return
        if path not in self.clips:
            self.clips.append(path)
            self.listbox.insert("end", "  " + clip_title(path))
        i = self.clips.index(path)
        self.listbox.selection_clear(0, "end")
        self.listbox.selection_set(i)
        self.listbox.see(i)
        self.show_text()

    def hear_hindi(self):
        """Plays the selected Hindi clip on this laptop. Nothing is sent to the model. While it plays,
        the same button (or H) stops it."""
        if self.preview is not None:
            self.stop_now()
            return
        if self.busy:
            return
        src = self.load_selected()
        if src is None:
            return
        self.busy = True
        self.player.clear()
        self.reset_view()
        self.result.config(text="")
        self.ref.config(text="")
        for f in src.frames:
            self.player.push(2, f)
        seconds = len(src.frames) * FRAME_S
        self.t_start = time.monotonic() + self.player.buffer_s
        self.preview = dict(src=src, until=self.t_start + seconds + 0.1, shown=0)
        self.hear_button(playing=True)
        self.now_playing.config(text=f"{clip_title(src.name)}  ·  {seconds:.1f} s  ·  Hindi only, not sent", fg=self.MUTED)

    def hear_button(self, playing):
        if playing:
            self.b_hear.config(text="Stop Hindi   H", bg="#F6C9C4", fg="#7A1F14",
                               activebackground="#EFB1AA", activeforeground="#7A1F14")
        else:
            self.b_hear.config(text="Play Hindi   H", bg=self.CARD, fg=self.INK,
                               activebackground=self.RULE, activeforeground=self.INK)

    def translate_selected(self):
        if self.busy:
            return
        src = self.load_selected()
        if src is not None:
            self.start(src, f"{clip_title(src.name)}  ·  {len(src.samples) / SR:.1f} s")

    def toggle_mic(self):
        if self.busy:
            if self.preview is None and isinstance(getattr(self, "source", None), MicSource) and not self.stopping:
                self.stopping = True
                self.set_stop()
                self.b_mic.config(text="Finishing…", state="disabled")
                self.now_playing.config(text="finishing…", fg=self.MUTED)
            return
        if not self.mic_confirmed:
            ok = self.messagebox.askyesno(
                "Before the mic opens",
                f"The English will play on:\n\n    {self.out_name}\n\nIs that the earphones? If it is the laptop "
                f"speakers, the mic will hear the English and feed it back into the model.")
            if not ok:
                return
            self.mic_confirmed = True
        if self.mic.stream is None:
            self.messagebox.showerror("Microphone", f"The microphone could not be opened: {self.mic.error}")
            return
        self.text.config(text="")
        self.pending_ref = ""
        src = MicSource(self.mic)                # sound is kept from this moment (and 0.3 s before)
        self.start(src, "● recording")
        self.now_playing.config(fg="#B3261E")
        self.t_start = src.t_start

    def stop_now(self):
        if self.preview is not None:
            self.preview = None
            self.hear_button(playing=False)
            self.player.clear()
            self.busy = False
            self.now_playing.config(text="stopped", fg=self.MUTED)
            return
        if self.busy and self.stop is not None:
            if isinstance(getattr(self, "source", None), MicSource):
                self.toggle_mic()
            else:
                self.set_stop()

    def start(self, source, label):
        self.busy = True
        self.source = source
        self.args.ear_mode_used = "both"
        self.player.clear()
        self.reset_view()
        self.result.config(text="")
        self.ref.config(text="")
        self.saved.config(text="")
        self.english_text.config(text="", fg=self.INK)
        self.text_pieces = []
        self.now_playing.config(text=label, fg=self.MUTED)
        self.b_mic.config(text="Stop mic   Space" if isinstance(source, MicSource) else "Mic   Space")
        self.stop = asyncio.Event()
        stop = self.stop

        async def job():
            try:
                folder, summary = await self.session(source, stop)
                self.events.put(("finished", {"summary": summary, "folder": folder}))
            except Exception as e:
                self.events.put(("failed", {"error": f"{type(e).__name__}: {e}"}))

        asyncio.run_coroutine_threadsafe(job(), self.loop)

    def quit(self):
        self.set_stop()
        self.mic.close()
        self.player.close()
        self.root.destroy()

    # -- updates
    def tick(self):
        self.update_view()
        self.root.after(40, self.tick)

    def update_view(self):
        while True:
            try:
                kind, kw = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "health":
                self.set_status(kw["state"])
            elif kind == "connected":
                if not isinstance(getattr(self, "source", None), MicSource):
                    self.t_start = time.monotonic()
            elif kind == "hindi":
                self.h_bars.append((kw["t"], kw["db"]))
                if self.h_on is None and kw["db"] > SPEECH_DB:
                    self.h_on = kw["t"]
            elif kind == "english":
                self.e_bars.append((kw["t"], kw["db"]))
                if self.e_on is None and kw["db"] > SPEECH_DB:
                    self.e_on = kw["t"]
                    if self.h_on is not None and self.INPUT == "Hindi":
                        self.result.config(text=f"Lag  {self.e_on - self.h_on:.1f} s")
            elif kind == "input_end":
                self.input_end_t = kw["t"]
            elif kind == "text":
                self.text_pieces.append(kw["text"])
                self.english_text.config(text=self.tail_text("".join(self.text_pieces).strip()))
            elif kind == "finished":
                self.finish(kw["summary"], kw["folder"])
            elif kind == "failed":
                self.busy = False
                self.stopping = False
                self.b_mic.config(text="Mic   Space", state="normal")
                self.result.config(text=f"Session failed: {kw['error']}")
                self.refresh_health()
        p = self.preview
        if p is not None:
            now = time.monotonic()
            heard = min(len(p["src"].frames), max(0, int((now - self.t_start) / FRAME_S)))
            for k in range(p["shown"], heard):
                self.h_bars.append((k * FRAME_S, db(p["src"].frames[k])))
            p["shown"] = heard
            if now >= p["until"]:
                self.preview = None
                self.hear_button(playing=False)
                self.busy = False
                self.now_playing.config(text=f"{clip_title(p['src'].name)}  ·  Hindi only, not sent", fg=self.MUTED)
        if self.busy and self.t_start is not None:
            self.t_now = max(0.0, time.monotonic() - self.t_start)
            self.timer.config(text=f"{self.t_now:5.1f} s")
        self.draw()

    def tail_text(self, t, limit=420):
        """The last part of a long text, so the newest words stay on screen."""
        return t if len(t) <= limit else "…" + t[-limit:].split(" ", 1)[-1]

    def finish(self, s, folder):
        self.busy = False
        self.stopping = False
        self.b_mic.config(text="Mic   Space", state="normal")
        if isinstance(getattr(self, "source", None), MicSource):
            self.now_playing.config(text="mic", fg=self.MUTED)
        if not s["text_stream_received"]:
            self.english_text.config(text="(no text from this server)", fg=self.MUTED)
        # the markers now use the session's own sound threshold, the same as info.json
        if s["hindi_speech_starts_s"] is not None:
            self.h_on = s["hindi_speech_starts_s"]
        if s["english_sound_starts_s"] is not None:
            self.e_on = s["english_sound_starts_s"]
        parts = []
        if s["english_after_hindi_s"] is not None:
            parts.append(f"Lag  {s['english_after_hindi_s']:.1f} s")
        else:
            parts.append("No English heard")
        if s["session_complete_after_input_end_s"] is not None:
            parts.append(f"done  {s['session_complete_after_input_end_s']:.1f} s after the Hindi ended")
        elif not s["session_complete_received"]:
            parts.append("no session_complete")
        if s["playback_gaps"]:
            parts.append(f"{s['playback_gaps']} gaps")
        self.result.config(text="        ".join(parts))
        if self.pending_ref and self.args.show_reference:
            self.ref.config(text="Reference:  " + self.pending_ref)
        self.saved.config(text=f"runs/{os.path.basename(folder)}")

    def draw(self):
        """Two strips on a fixed time scale. Once the session is longer than the window, the view moves
        with it and the start scrolls off to the left, as in a recorder."""
        c = self.canvas
        c.delete("all")
        w = max(c.winfo_width(), 400)
        h = int(c.cget("height"))
        k = self.STRIP
        x0, x1 = 96 * k, w - 20
        span = self.args.window
        end = max(span, self.t_now + 0.6)
        start = end - span
        x_of = lambda t: x0 + (x1 - x0) * (t - start) / span      # noqa: E731
        bw = max(1.0, (x1 - x0) * FRAME_S / span)
        rows = ((self.INPUT, self.h_bars, self.HINDI, 30 * k), ("English", self.e_bars, self.ENGLISH, 136 * k))
        for name, bars, color, y0 in rows:
            mid = y0 + 40 * k
            c.create_text(18, mid, text=name, anchor="w", fill=self.INK, font=("Calibri", 12, "bold"))
            c.create_line(x0, mid, x1, mid, fill=self.RULE)
            for t, d in bars:
                if t < start - FRAME_S or t > end:
                    continue
                a = max(0.0, min(1.0, (d + 60.0) / 55.0)) * 38 * k
                x = x_of(t)
                c.create_rectangle(x, mid - a, x + bw, mid + a, fill=color, outline="")
        step = 2 if span <= 30 else 5
        for t in range(int(math.ceil(start / step)) * step, int(end) + 1, step):
            x = x_of(t)
            c.create_line(x, h - 24 * k, x, h - 18 * k, fill=self.MUTED)
            c.create_text(x, h - 9 * k, text=f"{t}s", fill=self.MUTED, font=("Calibri", 10))
        if self.busy and self.t_start is not None:
            x = x_of(self.t_now)
            c.create_line(x, 10, x, h - 28 * k, fill=self.MUTED)
        if self.h_on is not None and start <= self.h_on <= end:
            x = x_of(self.h_on)
            c.create_line(x, 14, x, h - 28 * k, fill=self.HINDI, dash=(3, 3))
        if self.input_end_t is not None and start <= self.input_end_t <= end:
            x = x_of(self.input_end_t)
            c.create_line(x, 14, x, h - 28 * k, fill=self.MUTED, dash=(2, 4))
            c.create_text(x + 5, h - 36 * k, text=f"{self.INPUT} ended", anchor="w", fill=self.MUTED, font=("Calibri", 10))
        if self.e_on is not None and start <= self.e_on <= end:
            x = x_of(self.e_on)
            c.create_line(x, 14, x, h - 28 * k, fill=self.INK, dash=(5, 3), width=2)
            if self.h_on is not None and self.INPUT == "Hindi":
                c.create_text(x + 6, 14 * k, text=f"+{self.e_on - self.h_on:.1f} s", anchor="w", fill=self.INK,
                              font=("Calibri", 12, "bold"))

    def run(self):
        self.root.mainloop()


# ----------------------------------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--url", default="ws://127.0.0.1:8000/ws", help="the server's /ws")
    p.add_argument("--out", help="output device (name part or index): the earphones. Default: system default")
    p.add_argument("--mic-device", help="input device (name part or index). Default: system default")
    p.add_argument("--clips", default=os.path.join(HERE, "clips"), help="folder of Hindi clips")
    p.add_argument("--runs", default=os.path.join(HERE, "runs"), help="where sessions are saved")
    p.add_argument("--buffer", type=float, default=0.12, help="playback start buffer in seconds (network jitter)")
    p.add_argument("--title", default="Streaming Hindi → English")
    p.add_argument("--subtitle", default="Team 2477  ·  live demo")
    p.add_argument("--window", type=float, default=20.0, help="seconds shown in the strips; older audio scrolls off")
    p.add_argument("--show-reference", action="store_true",
                   help="after a clip, show the reference English (<clip>.en.txt) under the result")
    p.add_argument("--list-devices", action="store_true")
    p.add_argument("--check-only", action="store_true", help="check the server's /health and exit")
    p.add_argument("--replay", metavar="FOLDER", help="replay the sessions saved in FOLDER; needs no server")
    p.add_argument("--no-token", action="store_true", help="the server has no token (local stand-in test)")
    p.add_argument("--token-file", help="file holding the server token; "
                                        "keep it outside the project folders")
    args = p.parse_args()

    if args.list_devices:
        print(sd.query_devices())
        print("\nhost APIs:", ", ".join(h["name"] for h in sd.query_hostapis()))
        return
    if args.replay:
        import replay
        replay.ReplayApp(args, "", find_device(args.out, "output"), None).run()
        return
    if args.no_token:
        token = ""
    elif args.token_file:
        with open(args.token_file, encoding="utf-8") as f:
            token = f.read().strip()
    else:
        token = (os.environ.get("S2S_TEST_TOKEN") or getpass.getpass("server token (hidden): ")).strip()
    state = health(args.url, token)
    print("server /health:", state)
    if args.check_only:
        sys.exit(0 if state == "ok" else 1)
    os.makedirs(args.runs, exist_ok=True)
    args.ear_mode_used = "both"
    App(args, token, find_device(args.out, "output"), find_device(args.mic_device, "input")).run()


if __name__ == "__main__":
    main()
