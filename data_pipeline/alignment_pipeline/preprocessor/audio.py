# Audio: any recording -> mono 16-bit PCM WAV at 24 kHz, plus a 16 kHz copy for the aligners.
#
# Why each step is done this way is in docs/design_decisions.md (section "Audio").
import json
import math
import os
import shutil
import subprocess
from dataclasses import dataclass

import numpy as np
import soundfile as sf
import soxr

TARGET_SR = 24000        # what the dataset requires
ALIGN_SR = 16000         # what both acoustic models were trained on
PEAK = 0.999             # loudest sample allowed after conversion


@dataclass
class PreparedAudio:
    wav_path: str
    samples: np.ndarray          # mono float32 at TARGET_SR, exactly as written
    samples_16k: np.ndarray      # mono float32 at ALIGN_SR, never written to disk
    duration: float              # seconds, rounded down to whole milliseconds
    source_peak: float = None    # loudest decoded sample before scaling (None when reused)
    gain_db: float = None        # scaling applied to keep the peak at PEAK (None when reused)


# Convert source_path to wav_path (or reuse a valid existing one) and load both rates.
# A source that is already a mono 16-bit 24 kHz WAV is passed through byte for byte.
def prepare(source_path, wav_path, reuse=False):
    conversion = {}
    if not (reuse and is_valid_wav(wav_path)):
        if source_path.lower().endswith(".wav") and is_valid_wav(source_path):
            conversion = pass_through(source_path, wav_path)
        else:
            conversion = convert(source_path, wav_path)
    samples, sr = load_mono(wav_path)
    return PreparedAudio(
        wav_path=wav_path,
        samples=samples,
        samples_16k=resample(samples, sr, ALIGN_SR),
        duration=math.floor(len(samples) * 1000 / sr) / 1000,   # never longer than the audio
        source_peak=conversion.get("source_peak"),
        gain_db=conversion.get("gain_db"),
    )


# Decode the first audio stream with ffmpeg: (samples[n, channels] float32, sample rate).
def decode(path):
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
                            "stream=sample_rate,channels", "-of", "json", path],
                           capture_output=True, text=True, check=True)
    stream = json.loads(probe.stdout)["streams"][0]
    sr, channels = int(stream["sample_rate"]), int(stream["channels"])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", path, "-map", "0:a:0", "-vn",
                          "-map_metadata", "-1", "-ar", str(sr), "-ac", str(channels),
                          "-f", "f32le", "-c:a", "pcm_f32le", "pipe:1"], capture_output=True, check=True).stdout
    if len(raw) % (4 * channels):
        raise RuntimeError(f"{path}: decoded {len(raw)} bytes, not a whole number of {channels}-channel frames")
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, channels), sr


# Write source_path as mono 16-bit 24 kHz WAV. Returns {"source_peak", "gain_db"}.
#
# Channels are averaged; resampling is soxr VHQ; a clip whose decoded peak is
# above full scale is scaled down rather than clipped; no metadata is written,
# so the same input always gives the same bytes. The file is written under a
# temporary name and renamed, so a crash never leaves a half-written WAV.
def convert(source_path, wav_path):
    os.makedirs(os.path.dirname(os.path.abspath(wav_path)), exist_ok=True)
    x, sr = decode(source_path)
    y = resample(x.mean(axis=1), sr, TARGET_SR)
    peak = float(np.max(np.abs(y))) if len(y) else 0.0
    gain = PEAK / peak if peak > PEAK else 1.0
    pcm = np.round(np.clip(y * gain, -1.0, 1.0) * 32767.0).astype(np.int16)
    temporary = wav_path + ".tmp"
    sf.write(temporary, pcm, TARGET_SR, subtype="PCM_16", format="WAV")
    os.replace(temporary, wav_path)
    if not is_valid_wav(wav_path):
        raise RuntimeError(f"{wav_path}: conversion did not produce mono 16-bit {TARGET_SR} Hz WAV")
    return {"source_peak": round(peak, 4), "gain_db": round(20 * np.log10(gain), 2)}


# Use a file that is already in the dataset format as it is.
#
# Re-encoding would not be lossless: decoding 16-bit samples to float and writing them
# back scales by 32767/32768 and can apply the peak gain, which moves samples and breaks
# hashes that a ready-made build (feeding_engine/import_stitched.py) relies on. A hard
# link saves the disk space of a copy; a copy is made where links are not possible.
def pass_through(source_path, wav_path):
    os.makedirs(os.path.dirname(os.path.abspath(wav_path)), exist_ok=True)
    if os.path.abspath(source_path) != os.path.abspath(wav_path):
        temporary = wav_path + ".tmp"
        if os.path.exists(temporary):
            os.remove(temporary)
        try:
            os.link(source_path, temporary)
        except OSError:
            shutil.copyfile(source_path, temporary)
        os.replace(temporary, wav_path)
    samples, _ = sf.read(wav_path, dtype="float32")
    return {"source_peak": round(float(np.max(np.abs(samples))) if len(samples) else 0.0, 4), "gain_db": 0.0,
            "passed_through": True}


# True for a readable, non-empty, mono 16-bit WAV at TARGET_SR.
def is_valid_wav(path):
    try:
        info = sf.info(path)
    except Exception:
        return False
    return (info.format == "WAV" and info.subtype == "PCM_16" and info.samplerate == TARGET_SR
            and info.channels == 1 and info.frames > 0)


def load_mono(path):
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    return x.mean(axis=1), sr


def resample(x, sr, target):
    if sr == target:
        return np.asarray(x, dtype=np.float32)
    return soxr.resample(x, sr, target, quality="VHQ").astype(np.float32)


# Loudness, edge silence and clipping figures for the QA report.
#
# clipped_runs counts runs of at least clip_run full-scale samples: one
# full-scale sample is harmless, a run of them is real distortion.
def audio_stats(x, sr, silence_db=-45.0, window_s=0.02, clip_run=3):
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    rms = float(np.sqrt(np.mean(x ** 2))) if len(x) else 0.0
    n = max(1, int(sr * window_s))
    frames = x[: len(x) // n * n].reshape(-1, n)
    frame_rms = np.sqrt(np.mean(frames ** 2, axis=1)) if len(frames) else np.zeros(0)
    loud = frame_rms > 10 ** (silence_db / 20)
    lead = trail = len(frame_rms) * window_s
    if loud.any():
        idx = np.flatnonzero(loud)
        lead, trail = idx[0] * window_s, (len(frame_rms) - 1 - idx[-1]) * window_s
    full_scale = np.abs(x) >= PEAK
    runs = 0
    if full_scale.any():
        edges = np.diff(np.concatenate(([0], full_scale.astype(np.int8), [0])))
        runs = int(np.sum(np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1) >= clip_run))
    return {"peak": round(peak, 4),
            "rms_dbfs": round(20 * np.log10(rms) if rms > 0 else -120.0, 1),
            "lead_silence_s": round(float(lead), 2), "trail_silence_s": round(float(trail), 2),
            "clipped_samples": int(full_scale.sum()), "clipped_runs": runs}
