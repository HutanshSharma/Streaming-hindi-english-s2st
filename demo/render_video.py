"""Renders recorded sessions as a video of the demo window (Windows, ffmpeg needed).

    python render_video.py plan.json out.mp4
    python render_video.py plan.json picture.png --part 2 --still 12

The window is the one of live_demo.py, driven by replay.py on a clock that advances exactly one video
frame at a time, so the picture and the sound cannot drift apart and no part of the desktop is captured.
What is shown keeps the recorded timing 1:1; nothing is sped up, cut or regenerated. The only change is to
the sound level: the Hindi is lowered while the English speaks, so both can be followed.

plan.json: {"cards": {"intro": [...], "outro": [...]}, "clips": [{"session": folder, "title": ..., "note": ...}]}
"""
import argparse
import ctypes
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from ctypes import wintypes

import numpy as np

import live_demo as live
import replay

W, H, FPS = 1920, 1080, 30
CARD_S, TITLE_S, LEAD_S, HOLD_S = 6.5, 2.6, 0.5, 2.0
A_RATE = live.SR


class Clock:
    now = 0.0

    def monotonic(self):
        return self.now


class VideoApp(replay.ReplayApp):
    STRIP = 1.45
    SUBTITLE = ""

    def open_audio(self):
        class Silent:
            buffer_s = 0.0
            push = clear = close = lambda self, *a: None
        self.player, self.mic = Silent(), replay.NoMic()

    def make_root(self):
        root = self.tk.Tk()
        root.tk.call("tk", "scaling", 2.0)               # larger type for video
        root.overrideredirect(True)
        root.geometry(f"{W}x{H}+0+0")                    # Windows paints only windows on the desktop:
        root.after_idle(root.lower)                      # on it, but behind everything else
        root.geometry = root.state = lambda *a: None     # the window must keep this size
        return root

    def tick(self):                                      # step() replaces the live window's timer
        pass

    def key(self, *a, **k):
        pass

    def start(self, source, label):                      # events come from step(), not from a thread
        self.busy, self.source = True, source
        self.reset_view()
        for w in (self.result, self.ref, self.saved, self.english_text):
            w.config(text="", fg=self.INK if w is self.english_text else w.cget("fg"))
        self.text_pieces = []
        self.now_playing.config(text=label, fg=self.MUTED)
        self.todo = list(source.events)
        self.t0 = live.time.now
        self.events.put(("connected", {}))
        self.sent_end = False

    def step(self):
        s = getattr(self, "source", None)
        if s is not None and not self.sent_end:
            t = live.time.now - self.t0
            while self.todo and self.todo[0][0] <= t:
                _, kind, fields, _ = self.todo.pop(0)
                self.events.put((kind, fields))
            if not self.todo and t >= s.end:
                self.sent_end = True
                self.events.put(("finished", {"summary": s.info, "folder": s.folder}))
        self.update_view()
        self.root.update()

    def finish(self, s, folder):
        super().finish(s, folder)
        self.saved.config(text="")                       # no folder names in the video

    def card(self, lines):
        """A full-window card in the window's own style. lines: [[text, size, bold, colour], ...]"""
        tk = self.tk
        f = tk.Frame(self.root, bg=self.BG)
        f.place(x=0, y=0, relwidth=1, relheight=1)
        box = tk.Frame(f, bg=self.BG)
        box.place(relx=0.5, rely=0.5, anchor="center")
        for text, size, bold, colour in lines:
            font = ("Cambria" if bold else "Calibri", size) + (("bold",) if bold else ())
            tk.Label(box, text=text, font=font, fg=getattr(self, colour), bg=self.BG, justify="center",
                     wraplength=1500).pack(pady=(0, 18))
        return f


class Grab:
    """The window's own pixels (PrintWindow), whatever is in front of it."""

    def __init__(self, root):
        self.u, self.g = ctypes.windll.user32, ctypes.windll.gdi32
        for fn in (self.u.GetDC, self.g.CreateCompatibleDC, self.g.CreateCompatibleBitmap, self.g.SelectObject):
            fn.restype = ctypes.c_void_p
        self.u.GetDC.argtypes = [ctypes.c_void_p]
        self.g.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
        self.g.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
        self.g.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
        self.g.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT, wintypes.UINT,
                                     ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        self.u.PrintWindow.argtypes = [ctypes.c_void_p, ctypes.c_void_p, wintypes.UINT]
        self.hwnd = int(root.wm_frame(), 16)                    # the top-level window, canvas included
        dc = self.u.GetDC(None)
        self.dc = self.g.CreateCompatibleDC(dc)
        self.bmp = self.g.CreateCompatibleBitmap(dc, W, H)
        self.g.SelectObject(self.dc, self.bmp)
        self.head = np.zeros(1, dtype=[("size", "<u4"), ("w", "<i4"), ("h", "<i4"), ("planes", "<u2"), ("bits", "<u2"),
                                       ("rest", "<u4", 6)])
        self.head[0] = (40, W, -H, 1, 32, (0,) * 6)
        self.buf = np.empty((H, W, 4), dtype=np.uint8)

    def frame(self):
        if not self.u.PrintWindow(self.hwnd, self.dc, 2):
            raise RuntimeError("PrintWindow failed")
        if self.g.GetDIBits(self.dc, self.bmp, 0, H, self.buf.ctypes.data, self.head.ctypes.data, 0) != H:
            raise RuntimeError("GetDIBits failed")
        if self.buf[::40, ::40, :3].mean() < 128:                # the window is light: dark means not painted
            raise RuntimeError("the window was not painted")
        return self.buf


def soundtrack(s):
    """The English on the recorded timeline, over the Hindi, which is lowered while the English speaks.

    The Hindi is the unbroken recording the model was sent (hindi_sent.wav). Its copy in mix_playback.wav has every
    80 ms frame at the moment it left the laptop, a few ms early or late, which clicks at the seams."""
    n = live.FRAME
    english = s.mix[:, 1].astype(np.float32) / 32768.0
    hindi = np.concatenate(s.frames).astype(np.float32) / 32768.0
    x = np.zeros((max(len(english), len(hindi)), 2), dtype=np.float32)
    x[:len(hindi), 0], x[:len(english), 1] = hindi, english
    loud = np.array([live.db(s.mix[i:i + n, 1]) > live.SPEECH_DB for i in range(0, len(s.mix), n)], dtype=np.float32)
    loud = np.pad(loud, (0, -(-len(x) // n) - len(loud)))
    low = np.convolve(loud, np.ones(25), "same") > 0                # stay low for 1 s around each phrase
    gain = np.convolve(np.pad(np.where(low, 0.32, 0.85), 5, "edge"), np.hanning(13)[1:-1] / np.hanning(13).sum(), "valid")
    g = np.interp(np.arange(len(x)) / n, np.arange(len(gain)) + 0.5, gain)
    out = x[:, 0] * g + x[:, 1]
    return out * min(1.0, 0.95 / float(np.abs(out).max()))          # turned down as a whole, never clipped


def seconds_of(plan, part, s=None):
    """Length of one part of the video in frames, and where its session starts in it."""
    if part == "intro":
        return round(CARD_S * FPS), None
    if part == "outro":
        return round((CARD_S + 1.5) * FPS), None
    lead = round(TITLE_S * FPS) + round(LEAD_S * FPS)
    return lead + round((s.end + HOLD_S) * FPS), lead


def render_part(plan, here, part, out, still):
    """One card or one clip, as a silent video (or one picture of it)."""
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    live.time = replay.time = clock = Clock()
    folders = [os.path.normpath(os.path.join(here, c["session"])) for c in plan["clips"]]
    args = argparse.Namespace(title="Streaming Hindi → English", subtitle="", clips=os.path.join(here, plan.get("text", "clips")),
                              window=20.0, buffer=0.0, show_reference=False, runs="", url="", replay=here,
                              replay_folders=folders)                # the list in the plan's order
    app = VideoApp(args, "", None, None)
    app.status.pack_forget()
    app.root.update()
    app.right.unbind("<Configure>")                                  # the width is final: no more re-wrapping
    grab = Grab(app.root)
    base = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    enc = None if still is not None else subprocess.Popen(
        base + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-threads", "2", out],
        stdin=subprocess.PIPE)

    def put(n, picture):
        if enc:
            enc.stdin.write(picture)
        elif n >= still * FPS:
            subprocess.run(base + ["-frames:v", "1", "-update", "1", out], input=bytes(picture), check=True)
            os._exit(0)

    def card(lines, frames):
        f = app.card(lines)
        for _ in range(10):                                          # let Windows paint it before the picture is taken
            app.root.update()
            time.sleep(0.03)
        picture = grab.frame().tobytes()
        for n in range(frames):
            put(n, picture)
        f.destroy()

    if part in ("intro", "outro"):
        card(plan["cards"][part], seconds_of(plan, part)[0])
    else:
        c, i = plan["clips"][int(part)], int(part)
        app.listbox.selection_clear(0, "end")
        app.listbox.selection_set(i)
        app.show_text()
        s = app.load_selected()
        total, start = seconds_of(plan, part, s)
        first = round(TITLE_S * FPS)
        card([[c["title"], 30, True, "INK"], [c["note"], 18, False, "MUTED"]], first)
        for n in range(first, total):
            clock.now = n / FPS
            if n == start:
                app.translate_selected()
            app.step()
            put(n, grab.frame())
    enc.stdin.close()
    code = enc.wait()
    sys.stdout.flush()
    os._exit(code)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("plan")
    p.add_argument("out")
    p.add_argument("--part", help="only this part: intro, outro or a clip's number from 0 (used by the program itself)")
    p.add_argument("--still", type=float, help="with --part: one picture, T seconds into the part")
    a = p.parse_args()
    with open(a.plan, encoding="utf-8") as f:
        plan = json.load(f)
    here = os.path.dirname(os.path.abspath(a.plan))
    if a.part:
        render_part(plan, here, a.part, a.out, a.still)

    tmp = tempfile.mkdtemp()
    parts = ["intro"] + [str(i) for i in range(len(plan["clips"]))] + ["outro"]
    files = [os.path.join(tmp, f"{k}.mp4") for k in parts]
    jobs = [subprocess.Popen([sys.executable, "-B", os.path.abspath(__file__), a.plan, f, "--part", k])
            for k, f in zip(parts, files)]
    try:
        for k, j in zip(parts, jobs):
            if j.wait(timeout=600):
                sys.exit(f"part {k} failed")
    finally:
        for j in jobs:
            if j.poll() is None:
                j.kill()
    n, sound = 0, []
    for k in parts:
        s = replay.Session(os.path.join(here, plan["clips"][int(k)]["session"])) if k.isdigit() else None
        frames, start = seconds_of(plan, k, s)
        if s:
            sound.append(((n + start) / FPS, soundtrack(s)))
        n += frames
    track = np.zeros(int(n / FPS * A_RATE), dtype=np.float32)
    for t, x in sound:
        k = round(t * A_RATE)
        x = x[:len(track) - k]
        track[k:k + len(x)] += x
    wav, joined = os.path.join(tmp, "sound.wav"), os.path.join(tmp, "parts.txt")
    live.write_wav(wav, (track * 32767).astype(np.int16))
    with open(joined, "w", encoding="utf-8") as f:
        f.writelines(f"file '{x.replace(os.sep, '/')}'\n" for x in files)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", joined, "-i", wav, "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-map_metadata", "-1", "-movflags", "+faststart", a.out], check=True)
    shutil.rmtree(tmp)
    print(f"{a.out}: {n / FPS:.1f} s, {len(sound)} clips", flush=True)


if __name__ == "__main__":
    main()
