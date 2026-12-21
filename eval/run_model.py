"""Run the speech-to-speech model on a list of Part A records and save what it says.

For every record this writes the English audio, the English text the model
wrote while speaking, and the time each word came out, so that translation
quality, entity accuracy and lag can all be scored later without running the
model again. The same script scores the base checkpoint and any fine-tuned one
(--lora-weight, or another --model-weight).

Everything is read from local files; nothing is downloaded.

Output, under --out:
    wav/<record>.wav     the English speech, mono 16-bit 24 kHz, cut at the model's end-of-speech
    outputs.jsonl        one row per record: text, words with times, timing fields
    run_info.json        settings and speed

Times are on the timeline of the Hindi input: a word's time is the moment the
model produced it, counted in 80 ms frames from the start of the Hindi audio.

usage (inside a GPU job):
    python run_model.py --ids validation.txt --manifest manifest.jsonl --audio-root DIR \
        --config-path config.json --tokenizer tokenizer.model --mimi-weight mimi.safetensors \
        --model-weight model.safetensors --out runs/base_val
"""
import argparse
import json
import math
import os
import time
import wave

import torch
from moshi.models import loaders

from hibiki_zero.client_utils import audio_read, stack_and_pad_audio
from hibiki_zero.inference import add_input_eos, get_lmgen, seed_all

REPO = "kyutai/hibiki-zero-3b-pytorch-bf16"  # only a label here: every file is given by path


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def words_with_times(tokens, tokenizer, frame_seconds):
    """Group the text tokens of one clip into words; a word's time is its first token's frame."""
    words, ids, start = [], [], None
    for frame, tok in tokens:
        piece = tokenizer.id_to_piece(tok)
        if piece.startswith("▁") and ids:
            words.append({"word": tokenizer.decode(ids), "t": round(start * frame_seconds, 2)})
            ids, start = [], None
        if start is None:
            start = frame
        ids.append(tok)
    if ids:
        words.append({"word": tokenizer.decode(ids), "t": round(start * frame_seconds, 2)})
    return [w for w in words if w["word"].strip()]


def find_end(tokens, pad, eos, input_end):
    """Frame at which the model's speech ends, and how it was found.

    The end is the first end-of-speech token at or after the frame where the
    Hindi input ends. An end-of-speech token sampled while the speaker is still
    talking is ignored, as the model itself ignores it and keeps generating.
    Without one, the end is just after the last word.
    """
    early = sum(1 for t in tokens[:input_end] if t == eos)
    for frame in range(input_end, len(tokens)):
        if tokens[frame] == eos:
            return frame, True, early
    end = len(tokens) - 1
    while end > 0 and (tokens[end] <= pad or tokens[end] == eos):
        end -= 1
    return end + 1, False, early


def write_wav(path, wav, sample_rate):
    pcm = (wav.clamp(-1.0, 1.0) * 32767.0).round().to(torch.int16).cpu().numpy().tobytes()
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sample_rate)
        w.writeframes(pcm)


@torch.no_grad()
def run_batch(recs, a, mimi, lm, info, tokenizer, device):
    sr = mimi.sample_rate
    frame_seconds = 1.0 / mimi.frame_rate
    wavs = [audio_read(os.path.join(a.audio_root, r["audio"]), to_sample_rate=sr, mono=True)[0] for r in recs]
    durations = [w.shape[-1] / sr for w in wavs]
    frames = math.ceil((max(durations) + a.tail) * mimi.frame_rate)
    batch = stack_and_pad_audio(wavs, max_len=int(frames * sr / mimi.frame_rate))
    n = batch.shape[0]

    lm_gen = get_lmgen(lm, info, n)
    codes = torch.cat([mimi.encode(batch[i:i + a.codec_chunk].to(device)) for i in range(0, n, a.codec_chunk)])
    codes = add_input_eos(codes, mimi, durations)
    warmup = mimi.encode(torch.zeros(n, 1, int(sr / mimi.frame_rate) * lm_gen.max_delay, device=device))

    text, audio = [], []
    started = time.time()
    with lm_gen.streaming(n):
        for step in range(warmup.shape[-1]):
            lm_gen.step(warmup[:, :, step:step + 1])
        for step in range(codes.shape[-1]):
            out = lm_gen.step(codes[:, :, step:step + 1])
            if out is not None:
                text.append(out[:, 0, :])
                audio.append(out[:, 1:, :])
    seconds = time.time() - started
    text = torch.cat(text, dim=-1).cpu()   # B x T
    audio = torch.cat(audio, dim=-1)       # B x K x T

    rows = []
    pad, eos = tokenizer.pad_id(), tokenizer.eos_id()
    for k, rec in enumerate(recs):
        toks = text[k].tolist()
        input_end = min(math.ceil(durations[k] * mimi.frame_rate), len(toks) - 1)
        end, has_eos, early = find_end(toks, pad, eos, input_end)
        kept = [(f, t) for f, t in enumerate(toks[:end]) if t > pad]
        words = words_with_times(kept, tokenizer, frame_seconds)
        wav = mimi.decode(audio[k:k + 1, :, :max(end, 1)])[0]
        rel = f"wav/{rec['id']}.wav"
        write_wav(os.path.join(a.out, rel), wav[0], sr)
        rows.append({
            "id": rec["id"],
            "hi_duration": round(durations[k], 3),
            "en_audio": rel,
            "text": tokenizer.decode([t for _, t in kept]),
            "words": words,
            "first_word_time": words[0]["t"] if words else None,
            "last_word_time": words[-1]["t"] if words else None,
            "speech_end": round(end * frame_seconds, 2),
            "ended_by_model": has_eos,
            "early_end_tokens": early,
        })
    return rows, seconds, sum(durations)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ids", required=True, help="text file of record ids to run")
    p.add_argument("--manifest", required=True, help="Part A manifest.jsonl (needs the rows of those ids)")
    p.add_argument("--audio-root", required=True, help="folder that the manifest's audio paths are relative to")
    p.add_argument("--config-path", required=True)
    p.add_argument("--tokenizer", required=True)
    p.add_argument("--mimi-weight", required=True)
    p.add_argument("--model-weight", required=True)
    p.add_argument("--lora-weight", default=None)
    p.add_argument("--out", required=True)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--codec-chunk", type=int, default=8, help="clips encoded by the codec at a time")
    p.add_argument("--tail", type=float, default=25.0, help="seconds the model may keep speaking after the Hindi ends")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--limit", type=int, default=0, help="run only the first N records (for a timing test)")
    a = p.parse_args()

    with open(a.ids, encoding="utf-8") as f:
        ids = [x.strip() for x in f if x.strip()]
    wanted = set(ids)
    recs = {r["id"]: r for r in read_jsonl(a.manifest) if r["id"] in wanted}
    missing = [i for i in ids if i not in recs]
    if missing:
        raise SystemExit(f"{len(missing)} ids are not in the manifest, e.g. {missing[:3]}")

    os.makedirs(os.path.join(a.out, "wav"), exist_ok=True)
    out_path = os.path.join(a.out, "outputs.jsonl")
    done = {r["id"] for r in read_jsonl(out_path)} if os.path.exists(out_path) else set()
    todo = sorted((recs[i] for i in ids if i not in done), key=lambda r: r["duration"])
    if a.limit:
        todo = todo[:a.limit]
    print(f"{len(ids)} records listed, {len(done)} already done, {len(todo)} to run", flush=True)

    if not torch.cuda.is_available():
        raise SystemExit("No GPU is visible. Run this inside a GPU job (srun --gres=gpu:1 ...), not on the login node.")
    print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)
    seed_all(a.seed)
    device = "cuda"
    info = loaders.CheckpointInfo.from_hf_repo(
        REPO, a.model_weight, a.mimi_weight, a.tokenizer,
        lora_weights=a.lora_weight, config_path=a.config_path,
    )
    mimi = info.get_mimi(device=device)
    tokenizer = info.get_text_tokenizer()
    lm = info.get_moshi(device=device, dtype=torch.bfloat16, fuse_lora=True)

    total_seconds = total_audio = 0.0
    with open(out_path, "a", encoding="utf-8") as f:
        for i in range(0, len(todo), a.batch_size):
            batch = todo[i:i + a.batch_size]
            rows, seconds, audio_seconds = run_batch(batch, a, mimi, lm, info, tokenizer, device)
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            total_seconds += seconds
            total_audio += audio_seconds
            print(f"{min(i + a.batch_size, len(todo))}/{len(todo)} records, last batch {seconds:.0f} s "
                  f"for {audio_seconds / 60:.1f} min of Hindi", flush=True)

    run_info = {
        "records_run_now": len(todo),
        "model_weight": os.path.basename(a.model_weight),
        "lora_weight": os.path.basename(a.lora_weight) if a.lora_weight else None,
        "sampling": info.lm_gen_config,
        "seed": a.seed,
        "batch_size": a.batch_size,
        "tail_seconds": a.tail,
        "generation_seconds": round(total_seconds, 1),
        "hindi_audio_seconds": round(total_audio, 1),
    }
    with open(os.path.join(a.out, "run_info.json"), "w", encoding="utf-8") as f:
        json.dump(run_info, f, indent=1)
    print(json.dumps(run_info, indent=1))


if __name__ == "__main__":
    main()
