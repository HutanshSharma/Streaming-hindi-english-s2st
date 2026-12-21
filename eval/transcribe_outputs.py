"""Transcribe the model's English speech with Whisper, with a time for every word.

Reads a run folder written by run_model.py (outputs.jsonl and wav/) and writes
asr.jsonl beside it: for each record the recognised English text and each
word's start and end time. The output audio starts at the start of the Hindi
input, so these word times are on the Hindi timeline and give the lag directly.

The recogniser is used only to score the system; it is not part of it.
Settings follow the transcript check used for the Part A recordings
(faster-whisper large-v3, beam 5, no conditioning on previous text, voice-activity
filter on), with English as the language and word timestamps turned on.

usage (inside a GPU job):
    python transcribe_outputs.py --run runs/base_val
"""
import argparse
import glob
import json
import os
import site
import sys
import time
import wave


def prepare_cuda_libraries():
    """Let the recogniser find the CUDA libraries that pip installed in this environment."""
    roots = site.getsitepackages()
    if sys.platform == "win32":
        dirs = sorted({os.path.dirname(p) for r in roots
                       for p in glob.glob(os.path.join(r, "nvidia", "**", "*.dll"), recursive=True)})
        for d in dirs:
            try:
                os.add_dll_directory(d)
            except OSError:
                pass
        if dirs:
            os.environ["PATH"] = os.pathsep.join(dirs + [os.environ.get("PATH", "")])
        return
    dirs = sorted({os.path.dirname(p) for r in roots
                   for p in glob.glob(os.path.join(r, "nvidia", "*", "lib", "*.so*"))})
    if dirs and not os.environ.get("ASR_LIBRARIES_SET"):
        current = os.environ.get("LD_LIBRARY_PATH", "")
        os.environ["LD_LIBRARY_PATH"] = os.pathsep.join(dirs + ([current] if current else []))
        os.environ["ASR_LIBRARIES_SET"] = "1"
        os.execv(sys.executable, [sys.executable] + sys.argv)  # the path is read at start-up


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def load_done(path):
    """Ids already transcribed. A line cut short by a stopped run is dropped from the file."""
    if not os.path.exists(path):
        return set()
    good, bad = [], 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                good.append((json.loads(line)["id"], line.rstrip("\n")))
            except (json.JSONDecodeError, KeyError, TypeError):
                bad += bool(line.strip())
    if bad:
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(line + "\n" for _, line in good))
    return {i for i, _ in good}


def read_wav_16k(path):
    """Read a mono 16-bit WAV and return float samples at 16 kHz, the rate Whisper expects.

    The file is decoded here rather than by the recogniser's own reader, which
    fails with some versions of its audio library.
    """
    import numpy as np
    with wave.open(path) as w:
        rate, channels = w.getframerate(), w.getnchannels()
        if w.getsampwidth() != 2:
            raise ValueError(f"{path}: not 16-bit")
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    if channels > 1:
        x = x.reshape(-1, channels).mean(axis=1)
    if rate == 16000 or len(x) == 0:
        return x
    if rate != 24000:
        raise ValueError(f"{path}: expected 24 kHz or 16 kHz, got {rate}")
    # 24 kHz to 16 kHz: insert zeros (48 kHz), low-pass below 8 kHz, keep every third sample
    up = np.zeros(len(x) * 2, dtype=np.float32)
    up[::2] = x
    n = np.arange(121) - 60
    cutoff = 7500.0 / 24000.0
    taps = cutoff * np.sinc(cutoff * n) * np.hamming(121)
    taps = (2.0 * taps / taps.sum()).astype(np.float32)
    return np.convolve(up, taps, mode="same")[::3].astype(np.float32)


def transcribe(model, path):
    audio = read_wav_16k(path)
    if len(audio) < 1600:  # under a tenth of a second: the model said nothing
        return {"asr_text": "", "words": [], "audio_seconds": round(len(audio) / 16000, 2), "avg_logprob": None}
    segments, info = model.transcribe(
        audio, language="en", beam_size=5, condition_on_previous_text=False,
        vad_filter=True, word_timestamps=True)
    segments = list(segments)
    words = [{"word": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2),
              "p": round(w.probability, 3)}
             for s in segments for w in (s.words or []) if w.word.strip()]
    return {
        "asr_text": " ".join(s.text.strip() for s in segments).strip(),
        "words": words,
        "audio_seconds": round(info.duration, 2),
        "avg_logprob": round(sum(s.avg_logprob for s in segments) / len(segments), 3) if segments else None,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", required=True, help="run folder written by run_model.py")
    p.add_argument("--model", default="large-v3", help="faster-whisper model name or folder")
    p.add_argument("--device", default="cuda", choices=["cuda", "cpu"])
    p.add_argument("--limit", type=int, default=0, help="transcribe only the first N records (for a test)")
    a = p.parse_args()

    prepare_cuda_libraries()
    from faster_whisper import WhisperModel

    rows = list(read_jsonl(os.path.join(a.run, "outputs.jsonl")))
    out_path = os.path.join(a.run, "asr.jsonl")
    done = load_done(out_path)
    todo = [r for r in rows if r["id"] not in done]
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(rows)} records in the run, {len(done)} already transcribed, {len(todo)} to do", flush=True)

    model = WhisperModel(a.model, device=a.device, compute_type="float16" if a.device == "cuda" else "int8")
    print(f"Whisper {a.model} on {a.device}", flush=True)

    started = time.time()
    audio = 0.0
    with open(out_path, "a", encoding="utf-8") as f:
        for i, r in enumerate(todo, 1):
            result = transcribe(model, os.path.join(a.run, r["en_audio"]))
            audio += result["audio_seconds"]
            f.write(json.dumps(dict(id=r["id"], **result), ensure_ascii=False) + "\n")
            if i % 25 == 0 or i == len(todo):
                f.flush()
                print(f"{i}/{len(todo)} records, {time.time() - started:.0f} s so far", flush=True)
    print(f"done: {audio / 60:.1f} min of English audio in {time.time() - started:.0f} s; results in {out_path}")


if __name__ == "__main__":
    main()
