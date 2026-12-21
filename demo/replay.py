"""Replays saved live sessions in the demo window, at the timing they really had. No server, no GPU.

A session folder is what live_demo.py saved when the model was running: the Hindi that was sent, the
English that came back, the stereo playback timeline (mix_playback.wav: Hindi left, English right) and
the arrival time of every text piece (english_text_timed.tsv). Sessions from before the server sent text have
none; if captions_from_speech.tsv is there, it is shown instead: a Whisper transcript made afterwards from the
recorded English, each word at the time it is heard. The window says which of the two it shows. Nothing is generated here:

    Hindi frames    at the real-time pace they were sent
    English audio   at its place on the recorded playback timeline, pauses included
    English text    at the recorded arrival time of each piece
    end             when the server's session_complete arrived

The window says that it is a replay, and when the session was recorded.
"""
import asyncio
import csv
import datetime
import glob
import json
import os
import sys
import time

import numpy as np

import live_demo as live
if "__main__" in sys.modules and getattr(sys.modules["__main__"], "__file__", "").endswith("live_demo.py"):
    live = sys.modules["__main__"]                    # started as a script: use that copy, not a second one


class Session:
    """One saved session, as the list of (time, kind, fields) events the live window received."""

    def __init__(self, folder):
        self.folder = folder
        with open(os.path.join(folder, "info.json"), encoding="utf-8") as f:
            self.info = json.load(f)
        self.name = self.info["input"]
        F = live.FRAME
        hindi = live.read_wav_24k(os.path.join(folder, "hindi_sent.wav"))
        english = live.read_wav_24k(os.path.join(folder, "english_received.wav"))
        import wave
        with wave.open(os.path.join(folder, "mix_playback.wav"), "rb") as w:
            self.mix = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, 2).copy()
        self.frames = [hindi[i:i + F] for i in range(0, len(hindi), F)]
        ev = [(k * live.FRAME_S, "hindi", dict(t=k * live.FRAME_S, db=live.db(f), n=k + 1), f)
              for k, f in enumerate(self.frames)]
        eng = [english[i:i + F] for i in range(0, len(english), F)]
        self.english_at = self.place(eng, self.mix[:, 1])
        ev += [(t, "english", dict(t=t, db=live.db(f), n=k + 1), f)
               for k, (t, f) in enumerate(zip(self.english_at, eng))]
        timed = os.path.join(folder, "english_text_timed.tsv")
        captions = os.path.join(folder, "captions_from_speech.tsv")
        self.captioned = not os.path.exists(timed) and os.path.exists(captions)
        self.info.setdefault("text_stream_received", self.captioned)
        self.noise_only = os.path.exists(os.path.join(folder, "no_speech_in_input.txt"))
        rows = []
        if self.captioned or os.path.exists(timed):
            with open(captions if self.captioned else timed, encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
        for r in rows:
            t = float(r["heard_s" if self.captioned else "arrived_s"])
            ev.append((t, "text", dict(t=t, text=r["piece"]), None))
        end = len(self.frames) * live.FRAME_S
        ev.append((end, "input_end", dict(t=end), None))
        self.complete_at = end + (self.info["session_complete_after_input_end_s"] or 0.0)
        self.events = sorted(ev, key=lambda e: e[0])
        self.end = max(self.complete_at, self.english_at[-1] + live.FRAME_S if eng else 0.0, self.events[-1][0])

    @staticmethod
    def place(frames, track):
        """When each English frame started on the recorded timeline: where its samples are in the mix."""
        at, pos = [], 0
        for k, f in enumerate(frames):
            if not np.array_equal(track[pos:pos + len(f)], f):
                j = int(np.argmax(np.abs(f)))                       # look for the loudest sample first
                for c in np.flatnonzero(track[pos + j:] == f[j]) + pos:
                    if np.array_equal(track[c:c + len(f)], f):
                        pos = int(c)
                        break
                else:
                    raise ValueError(f"English frame {k} is not on the recorded timeline")
            at.append(pos / live.SR)
            pos += len(f)
        return at

    def recorded(self):
        d = datetime.datetime.fromisoformat(self.info["started"])
        return f"{d.day} {d:%B %Y, %H:%M}"


class NoMic:
    stream, error = None, "off in a replay"

    def close(self):
        pass


class ReplayApp(live.App):
    SUBTITLE = "Team 2477  ·  replay of recorded live sessions, original timing"

    def __init__(self, args, token, out_dev, mic_dev):
        args.subtitle = self.SUBTITLE
        folders = getattr(args, "replay_folders", None) or sorted(
            os.path.dirname(p) for p in glob.glob(os.path.join(args.replay, "*", "info.json")))
        self.sessions = {f: Session(f) for f in folders}
        if not self.sessions:
            sys.exit(f"no saved sessions in {args.replay}")
        super().__init__(args, token, out_dev, mic_dev)
        self.root.title("Team 2477 - replay of recorded sessions")
        self.b_mic.pack_forget()                         # nothing to record or open without a model
        self.b_open.pack_forget()

    def open_audio(self):
        self.player = live.Player(self.out_dev, self.args.buffer)
        self.player.open()
        self.mic = NoMic()

    def list_clips(self):
        return list(self.sessions)

    def label_of(self, clip):
        return self.sessions[clip].name

    def refresh_health(self):
        path = self.selected_path()
        if path:
            s = self.sessions[path]
            kept = ("audio as received from the model     captions: Whisper transcript of the English, made afterwards"
                    if s.captioned else "audio and text as received from the model")
            self.status.config(text=f"REPLAY of a live session recorded {s.recorded()}     original timing     {kept}")

    def show_text(self):
        path = self.selected_path()
        if path:
            # the transcript lies next to the clip; a clip may have been renumbered since, so match its record id
            key = os.path.splitext(self.sessions[path].name)[0].split("_", 1)[-1]
            hits = glob.glob(os.path.join(self.args.clips, f"*{key}.hi.txt"))
            text = open(hits[0], encoding="utf-8").read().strip() if hits else ""
            self.text.config(text=text)
            self.INPUT = "Noise" if self.sessions[path].noise_only else "Hindi"
            self.refresh_health()

    def finish(self, s, folder):
        super().finish(s, folder)
        if self.INPUT == "Noise":                        # nothing was said, so there is no lag to report
            self.result.config(text="No one speaking in this recording")

    def load_selected(self):
        return self.sessions[self.selected_path()]

    def translate_selected(self):
        if not self.busy:
            s = self.load_selected()
            self.start(s, f"{s.name}  ·  {len(s.frames) * live.FRAME_S:.1f} s")

    def toggle_mic(self):
        pass

    def open_file(self):
        pass

    async def session(self, s, stop):
        t0 = time.monotonic()
        self.events.put(("connected", {}))
        for t, kind, fields, frame in s.events:
            while not stop.is_set() and time.monotonic() < t0 + t:
                await asyncio.sleep(min(0.02, max(0.0, t0 + t - time.monotonic())))
            if stop.is_set():
                break
            if kind == "english":
                self.player.push(2, frame)
            self.events.put((kind, fields))
        while not stop.is_set() and time.monotonic() < t0 + s.complete_at:
            await asyncio.sleep(0.02)
        return s.folder, s.info
