"""Measure how the model's text stream sits against its own speech.

For each record of a run folder (run_model.py output), compare the time of the
first text token with the moment the English audio actually becomes audible.
The result tells where a word's text token must be placed, relative to the
word's start in the audio, when building the text stream for fine-tuning.

usage:
    python text_audio_offset.py --run runs/base_val
"""
import argparse
import json
import os
import wave

import numpy as np


def onset_seconds(path, window=0.01):
    """Start of the first 10 ms window that is clearly louder than the clip's quiet level."""
    with wave.open(path) as w:
        rate = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    n = int(rate * window)
    if len(x) < 10 * n:
        return None
    rms = np.sqrt((x[: len(x) // n * n].reshape(-1, n) ** 2).mean(axis=1))
    level = 0.1 * np.percentile(rms, 95)
    loud = np.nonzero(rms > max(level, 0.003))[0]
    return None if len(loud) == 0 else float(loud[0] * window)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True)
    a = p.parse_args()
    diffs = []
    with open(os.path.join(a.run, "outputs.jsonl"), encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r.get("first_word_time") is None:
                continue
            t = onset_seconds(os.path.join(a.run, r["en_audio"]))
            if t is not None:
                diffs.append(t - r["first_word_time"])
    d = np.array(diffs)
    print(f"records measured: {len(d)}")
    print("audio onset minus first text token time, in seconds "
          "(positive: the text token comes before the sound):")
    print(f"  p10 {np.percentile(d, 10):+.2f}   median {np.median(d):+.2f}   p90 {np.percentile(d, 90):+.2f}")
    print(f"  in 80 ms frames: median {np.median(d) / 0.08:+.1f}")


if __name__ == "__main__":
    main()
