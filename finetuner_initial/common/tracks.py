"""Token grids from a pair set built by the pair builder (build_pairs.py): one English track per record.

    python main.py prepare_tracks --name A --part train --tracks <pair set> --held-out held_out.txt \
        --hindi-audio <folder that holds audio/> --hindi-manifest <final Part A manifest.jsonl>

`prepare` (pairs.py) places the Bulbul clips itself, following variants.json. This command instead reads a
pair set that already exists:

    <pair set>/pairs_manifest.jsonl      one row per record: record id, Hindi audio, English track, target
                                         text, Bulbul settings, and the placed sentences with their word times
    <pair set>/en_tracks/NNN/<record>_en.wav
    <pair set>/build_info.json           the builder's settings (kept in the training-pair manifest)

and writes exactly what `prepare` writes, under work/codes/:

    hindi/<NNN>/<record>.npy             Hindi codes, shared by every pair set
    <name>/<part>/<NNN>/<record>.npz     English codes and the text stream
    <name>/<part>.jsonl                  the training-pair manifest of this pair set

so training, the format check and the trial runs read it like any other variant (--variant <name>). The text
stream, the Hindi layout and every other convention come from pairs.py unchanged.

Parts: the training pair set leaves the held-out records out, so `--part train` reads it as it is and refuses
any row that is in --held-out. For `--part dev`, build the validation records as a pair set of their own with
the same builder settings (build_pairs.py --only validation.txt) and pass that folder as --tracks.
"""
import csv
import json
import math
import os
from pathlib import Path

import numpy as np

from finetuner_initial import settings as S
from finetuner_initial.common import pairs as P


def read_ids(path):
    if not path:
        return set()
    with open(path, encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


def prepare(name, tracks, part="train", held_out=None, cannot_judge=None, device="cuda", limit=None,
            mimi=None, tok=None):
    """Build the Hindi codes (once) and the grids of one pair set. Resumable."""
    tracks = Path(tracks)
    rows = [json.loads(line) for line in open(tracks / "pairs_manifest.jsonl", encoding="utf-8") if line.strip()]
    info_path = tracks / "build_info.json"
    settings = json.load(open(info_path, encoding="utf-8")).get("settings", {}) if info_path.exists() else {}
    records = {}
    for line in open(S.HINDI_MANIFEST, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            records[r["id"]] = r

    held = read_ids(held_out)
    if part == "train":
        if not held:
            raise SystemExit("--part train needs --held-out (the record ids kept for evaluation)")
        inside = [row["record_id"] for row in rows if row["record_id"] in held]
        if inside:
            raise SystemExit(f"{len(inside)} rows of {tracks} are held-out records (first: {inside[0]}): "
                             "this pair set must not be trained on")
    unknown = [row["record_id"] for row in rows if row["record_id"] not in records]
    if unknown:
        raise SystemExit(f"{len(unknown)} rows are not in {S.HINDI_MANIFEST} (first: {unknown[0]})")
    garbled = set()
    if cannot_judge:
        with open(cannot_judge, encoding="utf-8-sig") as f:
            garbled = {r["id"] for r in csv.DictReader(f)}
    heldout_text = {P._norm(s["en_text"]) for rid in held if rid in records for s in records[rid]["sentences"]
                    if len(s["en_text"].split()) >= 4}

    mimi = mimi or P.load_mimi(device)
    tok = tok or P.load_tokenizer()
    os.makedirs(S.CODES, exist_ok=True)
    if not (S.CODES / "warmup.npy").exists():
        np.save(S.CODES / "warmup.npy", P.encode(mimi, np.zeros(2 * S.FRAME, dtype=np.float32), 2))

    todo = rows[:limit] if limit else rows
    index_path = S.CODES / name / f"{part}.jsonl"
    os.makedirs(index_path.parent, exist_ok=True)
    done = set()
    if index_path.exists():
        done = {json.loads(line)["record_id"] for line in open(index_path, encoding="utf-8")}
    print(f"{name} / {part}: {len(todo)} records, {len(done)} already built", flush=True)
    skipped = 0
    with open(index_path, "a", encoding="utf-8") as index:
        for n, row in enumerate(todo, 1):
            rid, sub = row["record_id"], row["hi_audio"].split("/")[1]
            if rid in done:
                continue
            # Hindi codes, shared by every pair set
            hi_path = S.CODES / "hindi" / sub / f"{rid}.npy"
            if hi_path.exists():
                input_end = int(np.load(hi_path, mmap_mode="r").shape[1]) - S.TAIL_FRAMES
            else:
                hindi = P.read_wav(S.HINDI_AUDIO / row["hi_audio"])
                input_end = math.ceil(len(hindi) / S.SR * S.FPS)
                os.makedirs(hi_path.parent, exist_ok=True)
                np.save(str(hi_path) + ".part.npy", P.encode(mimi, hindi, input_end + S.TAIL_FRAMES))
                os.replace(str(hi_path) + ".part.npy", hi_path)
            # the English track, already placed on the Hindi timeline by the pair builder
            words = [{"word": w["word"], "start": w["start"], "end": w["end"]}
                     for s in row["sentences"] for w in s["words"]]
            text, eos = P.text_stream(words, tok, input_end)
            frames = eos + 1
            out_row = {"record_id": rid, "part": part, "variant": name}
            if frames > input_end + S.HINDI_SHIFT + S.TAIL_FRAMES:
                skipped += 1
                out_row.update(skipped=f"English runs {(frames - input_end) / S.FPS:.1f} s past the Hindi")
                index.write(json.dumps(out_row, ensure_ascii=False) + "\n")
                continue
            track = P.read_wav(tracks / row["en_track"])
            en = P.encode(mimi, track, frames + 2)[:, :frames]       # 2 spare frames: nothing is cut at the end
            out = S.CODES / name / part / sub / f"{rid}.npz"
            os.makedirs(out.parent, exist_ok=True)
            np.savez(str(out) + ".part.npz", en=en, text=np.asarray(text, dtype=np.int32))
            os.replace(str(out) + ".part.npz", out)
            rec = records[rid]
            shared = [P._norm(s["en_text"]) in heldout_text for s in rec["sentences"] if len(s["en_text"].split()) >= 4]
            out_row.update(
                frames=frames, input_end=input_end, eos_frame=eos, hindi_duration=row["hi_duration"],
                codes=f"{name}/{part}/{sub}/{rid}.npz", hindi_codes=f"hindi/{sub}/{rid}.npy",
                bulbul=row["bulbul"], placement=dict(settings, rule="placed by build_pairs.py; see build_info.json"),
                garbled=rid in garbled,
                text_in_heldout=part == "train" and bool(shared) and sum(shared) / len(shared) >= 0.5,
                hi_word_ends=[w["end"] for w in rec["hi_words"]],
                sentences=[{"hi_start": s["hi_start"], "hi_end": s["hi_end"], "target_text": s["target_text"],
                            "clip": s["clip"], "clip_sha256": s.get("clip_sha256"),
                            "en_start": s["en_start"], "en_end": s["en_end"],
                            "words": [{"word": w["word"], "start": w["start"], "end": w["end"]} for w in s["words"]]}
                           for s in row["sentences"]])
            index.write(json.dumps(out_row, ensure_ascii=False) + "\n")
            if n % 500 == 0:
                index.flush()
                print(f"  {part} {n}/{len(todo)}", flush=True)
    print(f"{name} / {part}: done ({skipped} skipped: English tail over {S.TAIL_FRAMES / S.FPS:.0f} s)", flush=True)
