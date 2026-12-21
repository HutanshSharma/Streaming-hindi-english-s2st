"""Training pairs as token grids: what `prepare` builds and what training reads.

One pair = one Part A record: its Hindi audio, the Bulbul clips of its sentences placed on the Hindi timeline
(the placement variant, variants.json), the English word times, and all of it as tokens:

    grid [33, F]   row 0       text stream (one token per 80 ms frame)
                   rows 1-16   English audio, Mimi codebooks 1-16 (what the model must say)
                   rows 17-32  Hindi audio, Mimi codebooks 1-16 (what the model hears)

Stored undelayed: the model's own forward pass applies the codebook delays (0 for text and the first codebook
of each stream, 2 frames for the rest). Conventions, all measured on the base model (README, "Conventions"):

- text: a word's tokens start in the frame its audio starts in, floor(start x 12.5), one token per frame, pushed
  later when the previous word's tokens are still running; the frame before a word is EPAD (0) when it is
  free; every other frame is PAD (3); one EOS (2) ends the pair, EOS_GAP frames after the last word's audio
  ends and at least EOS_AFTER_INPUT frames after the Hindi's end frame.
- Hindi: grid frame s holds Hindi frame s-1; frame 0 holds the second of the two warm-up silence frames the
  inference code feeds first. The Hindi is followed by encoded silence, and the frame right after the Hindi's
  end, ceil(duration x 12.5), is the input EOS marker (2048) on all 16 codebooks, as `hibiki-zero generate`
  does it.

Files under work/codes/:
    warmup.npy                         [16, 2] the two warm-up frames
    hindi/<NNN>/<record>.npy           [16, E + TAIL_FRAMES] int16, shared by every variant
    <variant>/<part>/<NNN>/<record>.npz  en [16, F] int16, text [F] int32
    <variant>/<part>.jsonl             the training-pair manifest of this variant: record id, target text,
                                       Bulbul settings, placement, clip and take per sentence, word times
"""
import csv
import json
import math
import os
import random
import re

import numpy as np
import torch

from finetuner_initial import settings as S


# ---------------------------------------------------------------- building

def load_mimi(device):
    from moshi.models import loaders
    cfg = json.load(open(S.UPSTREAM / "config.json"))
    return loaders.get_mimi(str(S.UPSTREAM / cfg["mimi_name"]), device=device, num_codebooks=S.N_IN).eval()


def load_tokenizer():
    import sentencepiece
    cfg = json.load(open(S.UPSTREAM / "config.json"))
    return sentencepiece.SentencePieceProcessor(str(S.UPSTREAM / cfg["tokenizer_name"]))


@torch.no_grad()
def encode(mimi, samples, n_frames):
    """float32 samples -> int16 codes [16, n_frames]; the audio is zero-padded (or cut) to n_frames frames."""
    x = torch.zeros(1, 1, n_frames * S.FRAME)
    n = min(len(samples), n_frames * S.FRAME)
    x[0, 0, :n] = torch.from_numpy(samples[:n])
    codes = mimi.encode(x.to(next(mimi.parameters()).device))[0]
    assert codes.shape == (S.N_IN, n_frames), codes.shape
    return codes.cpu().numpy().astype(np.int16)


def read_wav(path):
    """A 24 kHz mono 16-bit WAV as float32 samples."""
    import wave
    with wave.open(str(path)) as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (S.SR, 1, 2), path
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def place(record_id, sentences, clip_seconds, variant_name, v):
    """Start time of every English sentence clip (seconds, on the sample grid)."""
    starts, prev_end = [], None
    for i, (s, sec) in enumerate(zip(sentences, clip_seconds)):
        lag = max(v["min_lag"], v["lag_share"] * (s["hi_end"] - s["hi_start"]))
        if v.get("jitter"):
            lag += random.Random(f"{variant_name}|{record_id}|{i}").uniform(0.0, v["jitter"])
        start = s["hi_start"] + lag
        if prev_end is not None:
            start = max(start, prev_end + v["gap"])
        start = round(start * S.SR) / S.SR
        starts.append(start)
        prev_end = start + sec
    return starts


def text_stream(words, tok, input_end):
    """words: [{"word", "start", "end"}] on the pair timeline, in order. Returns (tokens up to and including
    the EOS, the EOS frame)."""
    cells, free = {}, 0
    for w in words:
        ids = tok.encode(w["word"])
        f = max(int(w["start"] * S.FPS), free)
        if f - 1 >= free:
            cells[f - 1] = S.EPAD
        for j, t in enumerate(ids):
            cells[f + j] = t
        free = f + len(ids)
    last_end = math.ceil(words[-1]["end"] * S.FPS) if words else 0
    eos = max(last_end + S.EOS_GAP, input_end + S.EOS_AFTER_INPUT, free)
    out = [cells.get(k, S.PAD) for k in range(eos)] + [S.EOS]
    return out, eos


def _norm(text):
    return " ".join(re.sub(r"[^a-z0-9' ]+", " ", text.lower()).split())


def variants():
    v = json.load(open(S.HERE / "variants.json", encoding="utf-8"))
    return {k: x for k, x in v.items() if not k.startswith("_")}


def prepare(variant, parts=("train", "dev", "test"), device="cuda", limit=None):
    """Build the Hindi codes (once) and the grids of one placement variant. Resumable."""
    v = variants()[variant]
    mimi, tok = load_mimi(device), load_tokenizer()
    split = json.load(open(S.SPLIT, encoding="utf-8"))["split"]
    records = [json.loads(line) for line in open(S.HINDI_MANIFEST, encoding="utf-8")]
    clips = {}
    for c in map(json.loads, open(S.CLIPS / "clips.jsonl", encoding="utf-8")):
        clips[(c["record_id"], c["sentence"])] = c
    garbled = set()
    cannot_judge = S.ROOT / "data" / "retranslation" / "output_audited" / "audit_cannot_judge.csv"
    if cannot_judge.exists():
        with open(cannot_judge, encoding="utf-8-sig") as f:
            garbled = {r["id"] for r in csv.DictReader(f)}
    heldout_text = {_norm(s["en_text"]) for r in records if split[r["id"]] != "train" for s in r["sentences"]
                    if len(s["en_text"].split()) >= 4}

    os.makedirs(S.CODES, exist_ok=True)
    if not (S.CODES / "warmup.npy").exists():
        np.save(S.CODES / "warmup.npy", encode(mimi, np.zeros(2 * S.FRAME, dtype=np.float32), 2))

    for part in parts:
        todo = [r for r in records if split[r["id"]] == part][:limit]
        index_path = S.CODES / variant / f"{part}.jsonl"
        os.makedirs(index_path.parent, exist_ok=True)
        done = set()
        if index_path.exists():
            done = {json.loads(line)["record_id"] for line in open(index_path, encoding="utf-8")}
        print(f"{variant} / {part}: {len(todo)} records, {len(done)} already built", flush=True)
        skipped = 0
        with open(index_path, "a", encoding="utf-8") as index:
            for n, r in enumerate(todo, 1):
                rid, sub = r["id"], r["audio"].split("/")[1]
                if rid in done:
                    continue
                # Hindi codes, shared by all variants
                hi_path = S.CODES / "hindi" / sub / f"{rid}.npy"
                hindi = read_wav(S.HINDI_AUDIO / r["audio"]) if not hi_path.exists() else None
                n_hindi = len(hindi) if hindi is not None else None
                if hindi is None:
                    input_end = int(np.load(hi_path, mmap_mode="r").shape[1]) - S.TAIL_FRAMES
                else:
                    input_end = math.ceil(n_hindi / S.SR * S.FPS)
                    os.makedirs(hi_path.parent, exist_ok=True)
                    np.save(str(hi_path) + ".part.npy", encode(mimi, hindi, input_end + S.TAIL_FRAMES))
                    os.replace(str(hi_path) + ".part.npy", hi_path)
                # the English track of this variant
                used = [clips[(rid, i)] for i in range(len(r["sentences"]))]
                audio = [read_wav(S.CLIPS / c["audio"]) for c in used]
                starts = place(rid, r["sentences"], [len(x) / S.SR for x in audio], variant, v)
                words = [{"word": w["word"], "start": round(st + w["start"], 3), "end": round(st + w["end"], 3)}
                         for c, st in zip(used, starts) for w in c["words"]]
                text, eos = text_stream(words, tok, input_end)
                frames = eos + 1
                row = {"record_id": rid, "part": part, "variant": variant}
                if frames > input_end + S.HINDI_SHIFT + S.TAIL_FRAMES:
                    skipped += 1
                    row.update(skipped=f"English runs {(frames - input_end) / S.FPS:.1f} s past the Hindi")
                    index.write(json.dumps(row, ensure_ascii=False) + "\n")
                    continue
                track = np.zeros((frames + 2) * S.FRAME, dtype=np.float32)
                for st, x in zip(starts, audio):
                    i = int(round(st * S.SR))
                    track[i:i + len(x)] = x[: len(track) - i]
                en = encode(mimi, track, frames + 2)[:, :frames]     # 2 spare frames: nothing is cut at the end
                out = S.CODES / variant / part / sub / f"{rid}.npz"
                os.makedirs(out.parent, exist_ok=True)
                np.savez(str(out) + ".part.npz", en=en, text=np.asarray(text, dtype=np.int32))
                os.replace(str(out) + ".part.npz", out)
                shared = [_norm(s["en_text"]) in heldout_text for s in r["sentences"] if len(s["en_text"].split()) >= 4]
                row.update(
                    frames=frames, input_end=input_end, eos_frame=eos, hindi_duration=r["duration"],
                    codes=f"{variant}/{part}/{sub}/{rid}.npz", hindi_codes=f"hindi/{sub}/{rid}.npy",
                    bulbul=S.BULBUL, placement=dict(v, rule="start = max(hi_start + max(min_lag, lag_share * hi_len) "
                                                          "+ U(0, jitter), previous end + gap)"),
                    garbled=rid in garbled,
                    text_in_heldout=part == "train" and bool(shared) and sum(shared) / len(shared) >= 0.5,
                    hi_word_ends=[w["end"] for w in r["hi_words"]],
                    sentences=[{"hi_start": s["hi_start"], "hi_end": s["hi_end"], "target_text": s["en_text"],
                                "clip": c["audio"], "take": c["take"], "clip_sha256": c["sha256"],
                                "en_start": round(st, 4), "en_end": round(st + len(x) / S.SR, 4),
                                "words": [{"word": w["word"], "start": round(st + w["start"], 3),
                                           "end": round(st + w["end"], 3)} for w in c["words"]]}
                               for s, c, st, x in zip(r["sentences"], used, starts, audio)])
                index.write(json.dumps(row, ensure_ascii=False) + "\n")
                if n % 500 == 0:
                    index.flush()
                    print(f"  {part} {n}/{len(todo)}", flush=True)
        print(f"{variant} / {part}: done ({skipped} skipped: English tail over {S.TAIL_FRAMES / S.FPS:.0f} s)", flush=True)


# ---------------------------------------------------------------- reading

class Pairs:
    """The pairs of one variant and part, as grids."""

    def __init__(self, variant, part, exclude=("garbled", "text_in_heldout"), limit=None, seed=0, max_frames=None):
        path = S.CODES / variant / f"{part}.jsonl"
        if not path.exists():
            raise SystemExit(f"{path} is missing: run  python main.py prepare --variant {variant}")
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        self.n_skipped = sum("skipped" in r for r in rows)
        self.n_excluded = sum("skipped" not in r and any(r.get(f) for f in exclude) for r in rows)
        self.items = [r for r in rows if "skipped" not in r and not any(r.get(f) for f in exclude)]
        if max_frames:                                   # only pairs up to this length (small GPUs, smoke tests)
            self.items = [r for r in self.items if r["frames"] <= max_frames]
        if limit:
            self.items = random.Random(seed).sample(self.items, min(limit, len(self.items)))
        self.variant, self.part = variant, part
        self.warmup = np.load(S.CODES / "warmup.npy").astype(np.int64)

    def __len__(self):
        return len(self.items)

    def hindi_row(self, item, frames, shift=S.HINDI_SHIFT):
        """Hindi rows [16, frames] as the model receives them: `shift` warm-up silence frames first, then the
        Hindi with the input EOS. (shift is a parameter only for the format check.)"""
        hi = np.load(S.CODES / item["hindi_codes"]).astype(np.int64)
        hi[:, min(item["input_end"], hi.shape[1] - 1)] = S.INPUT_EOS
        out = np.full((S.N_IN, frames), S.ZERO, dtype=np.int64)
        out[:, :shift] = self.warmup[:, 1:2]
        n = min(frames - shift, hi.shape[1])
        out[:, shift:shift + n] = hi[:, :n]
        return out

    def grid(self, i):
        item = self.items[i]
        z = np.load(S.CODES / item["codes"])
        frames = item["frames"]
        g = np.full((1 + S.N_OUT + S.N_IN, frames), S.ZERO, dtype=np.int64)
        g[0] = z["text"]
        g[1:1 + S.N_OUT] = z["en"]
        g[1 + S.N_OUT:] = self.hindi_row(item, frames)
        return torch.from_numpy(g)


def collate(grids):
    """[33, F_i] grids -> [B, 33, max F], padded with ZERO (no input, no loss)."""
    out = torch.full((len(grids), grids[0].shape[0], max(g.shape[1] for g in grids)), S.ZERO, dtype=torch.long)
    for b, g in enumerate(grids):
        out[b, :, : g.shape[1]] = g
    return out


def batches(pairs, batch_size, seed):
    """Endless batches of indices. Pairs of similar length go together (less padding); the order of the
    batches and the membership of the length groups change every epoch."""
    rng = random.Random(seed)
    while True:
        order = list(range(len(pairs)))
        rng.shuffle(order)
        chunk = batch_size * 50
        out = []
        for a in range(0, len(order), chunk):
            group = sorted(order[a:a + chunk], key=lambda i: pairs.items[i]["frames"])
            out += [group[b:b + batch_size] for b in range(0, len(group), batch_size)]
        rng.shuffle(out)
        yield from out
