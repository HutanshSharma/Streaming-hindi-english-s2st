"""A stand-in for the model, for testing the server's protocol handling without a GPU.

It is used only when S2S_BACKEND=fake and is not copied into the container. It "speaks" a tone
from 1 s after the start until a short while after the input ends, then reports that it has
finished. Environment variables change its behaviour for the tests:

    FAKE_LOAD_SECONDS   how long loading takes (0)
    FAKE_STEP_SECONDS   how long one frame takes (0.005)
    FAKE_TAIL_FRAMES    frames it keeps speaking after the input ends (20)
    FAKE_NEVER_END=1    it never reports the end (tests the time limits)
    FAKE_FAIL_AT        the step with this number raises an error (0 = never)
"""
import math
import os
import struct
import time

FRAME_SAMPLES = 1920
TONE = b"".join(struct.pack("<h", int(6000 * math.sin(2 * math.pi * 440 * n / 24000))) for n in range(FRAME_SAMPLES))
SILENCE = bytes(FRAME_SAMPLES * 2)


class FakeBackend:
    def __init__(self):
        self.load_seconds = float(os.environ.get("FAKE_LOAD_SECONDS", "0"))
        self.step_seconds = float(os.environ.get("FAKE_STEP_SECONDS", "0.005"))
        self.tail_frames = int(os.environ.get("FAKE_TAIL_FRAMES", "20"))
        self.never_end = os.environ.get("FAKE_NEVER_END") == "1"
        self.fail_at = int(os.environ.get("FAKE_FAIL_AT", "0"))
        self.n = 0
        self.ended_at = None

    def load(self):
        time.sleep(self.load_seconds)

    def start_session(self):
        self.n = 0
        self.ended_at = None

    def step(self, pcm, end_of_input):
        if len(pcm) != FRAME_SAMPLES * 2:
            raise ValueError(f"frame of {len(pcm)} bytes")
        if end_of_input:
            if self.ended_at is not None:
                raise ValueError("the end-of-input marker was given twice")
            self.ended_at = self.n
        time.sleep(self.step_seconds)
        self.n += 1
        if self.fail_at and self.n == self.fail_at:
            raise RuntimeError("step failure requested by FAKE_FAIL_AT")
        after = None if self.ended_at is None else self.n - self.ended_at
        if after is not None and after > self.tail_frames + 5 and not self.never_end:
            return None, False, True
        speaking = self.n > 12 and (after is None or after <= self.tail_frames)
        return (TONE if speaking else SILENCE), speaking and self.n % 4 == 0, False
