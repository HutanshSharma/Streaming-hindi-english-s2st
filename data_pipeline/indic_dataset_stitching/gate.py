"""Step 3 of 5. Measures every planned chunk and saves the results to archive/<batch>/gate.jsonl.

This is the only step that runs models (Silero VAD and ECAPA speaker embeddings). build.py reads the saved results, so a
rebuild needs neither models nor network. Both parts stream their work and can resume after a crash.
"""
import hashlib
import io
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
import soundfile as sf

import config as C
import rules as R
from fetch import chunk_file

FRAME = 320  # 20 ms at 16 kHz
SR = 16000
WINDOW = 3 * SR
MAX_BATCH_SAMPLES = 96 * SR
MAX_BATCH_ITEMS = 32


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))) + 1e-12)


def db(v):
    return float(20 * np.log10(max(v, 1e-12)))


def decode(path):
    raw = open(chunk_file(path), "rb").read()
    x, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    return x.mean(axis=1), sr


_vad = None


def _load_vad():
    global _vad
    if _vad is None:
        import torch
        from silero_vad import load_silero_vad

        torch.set_num_threads(1)
        _vad = load_silero_vad()
    return _vad


def measure(item):
    """Signal measurements and speech detection for one chunk. Runs in a worker process."""
    path, dur = item
    try:
        raw = open(chunk_file(path), "rb").read()
        x, sr = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
        x = x.mean(axis=1)
    except Exception as e:  # corrupt audio is a reject reason, not a crash
        return dict(path=path, error=repr(e)[:200])
    if sr != SR or len(x) < FRAME * 3:
        return dict(path=path, error=f"unexpected sample rate or length: {sr}, {len(x)}")
    import torch
    from silero_vad import get_speech_timestamps

    n = len(x) // FRAME
    fr = np.sqrt(np.mean(x[: n * FRAME].reshape(n, FRAME) ** 2, axis=1) + 1e-12)
    floor, level = np.percentile(fr, 10), np.percentile(fr, 95)
    ts = get_speech_timestamps(torch.from_numpy(x.copy()), _load_vad(), sampling_rate=SR, return_seconds=False, threshold=0.5,
                               min_silence_duration_ms=150, speech_pad_ms=30)
    speech = sum(t["end"] - t["start"] for t in ts)
    total = rms(x)
    w1, w2 = int(0.01 * SR), int(0.03 * SR)
    # Background level from audio with no detected speech. Chunks cut tightly around speech have too little to measure, so None.
    mask = np.ones(len(x), bool)
    for t in ts:
        mask[max(0, t["start"] - 160):t["end"] + 160] = False
    noise = round(db(rms(x[mask])), 2) if mask.sum() >= int(0.1 * SR) else None
    spec = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return dict(
        path=path, sha1=hashlib.sha1(x.tobytes()).hexdigest(), sr=sr, samples=len(x), dur_error=round(abs(len(x) / sr - dur), 4),
        peak=round(float(np.abs(x).max()), 4), clipped=round(float(np.mean(np.abs(x) >= 0.999)), 6),
        rms_db=round(db(total), 2), speech_db=round(db(float(level)), 2), floor_db=round(db(float(floor)), 2), noise_db=noise, snr_db=round(db(float(level)) - db(float(floor)), 2),
        vad=[[int(t["start"]), int(t["end"])] for t in ts], vad_ratio=round(speech / len(x), 4),
        edge_start=round(rms(x[w1:w2]) / total, 4), edge_end=round(rms(x[-w2:-w1]) / total, 4),
        hf_share=float(f"{spec[(f > 4200) & (f < 7800)].sum() / max(spec[f < 7800].sum(), 1e-9):.3e}"),
    )


def speech_only(path, vad):
    x, _ = decode(path)
    mask = np.zeros(len(x), bool)
    for a, b in vad:
        mask[a:b] = True
    return x[mask]


class Embedder:
    def __init__(self):
        import torch
        from speechbrain.inference.speaker import EncoderClassifier
        from speechbrain.utils.fetching import LocalStrategy

        self.torch = torch
        self.dev = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.model = EncoderClassifier.from_hparams(source="speechbrain/spkrec-ecapa-voxceleb", savedir=os.path.join(C.WORK, "models", "ecapa"),
                                                    run_opts={"device": self.dev}, local_strategy=LocalStrategy.COPY)

    def __call__(self, batch):
        """Embeds a list of audio arrays. On a memory error the batch is halved and retried, so one large batch cannot end a long run."""
        torch = self.torch
        longest = max(len(a) for a in batch)
        wav = torch.zeros(len(batch), longest)
        lens = torch.zeros(len(batch))
        for i, a in enumerate(batch):
            wav[i, : len(a)] = torch.from_numpy(a.copy())
            lens[i] = len(a) / longest
        try:
            with torch.no_grad():
                e = self.model.encode_batch(wav.to(self.dev), lens.to(self.dev)).squeeze(1)
                return torch.nn.functional.normalize(e, dim=1).cpu().numpy()
        except Exception as err:
            if "out of memory" not in str(err).lower() or len(batch) == 1:
                raise
            torch.cuda.empty_cache()
            mid = len(batch) // 2
            return np.concatenate([self(batch[:mid]), self(batch[mid:])])


def embeddings(results, outdir):
    """Streams speech through the model and writes parts to disk. Holds only one batch of audio in memory at a time."""
    part_dir = os.path.join(C.WORK, "emb_" + C.BATCH)
    os.makedirs(part_dir, exist_ok=True)
    done = set()
    for f in sorted(os.listdir(part_dir)):
        if f.endswith(".json"):
            done.update(k[0] for k in json.load(open(os.path.join(part_dir, f))))
    todo = [r for r in results if "error" not in r and r["vad_ratio"] * r["samples"] >= C.GATE["speaker_min_s"] * SR and r["path"] not in done]
    todo.sort(key=lambda r: r["vad_ratio"] * r["samples"])
    print(f"embedding {len(todo)} chunks, {len(done)} already done", flush=True)
    if not todo:
        return part_dir
    embed = Embedder()
    start = time.time()
    keys, vecs = [], []
    part = len([f for f in os.listdir(part_dir) if f.endswith(".json")])
    whole, wkeys, windows, wind_keys = [], [], [], []

    def flush_whole():
        if whole:
            e = embed(list(whole))
            keys.extend([k, -1] for k in wkeys)
            vecs.append(e)
            whole.clear()
            wkeys.clear()

    def flush_windows():
        if windows:
            e = embed(list(windows))
            keys.extend(wind_keys)
            vecs.append(e)
            windows.clear()
            wind_keys.clear()

    def save():
        nonlocal part, keys, vecs
        if not vecs:
            return
        np.save(os.path.join(part_dir, f"part{part:05d}.npy"), np.concatenate(vecs).astype(np.float32))
        json.dump(keys, open(os.path.join(part_dir, f"part{part:05d}.json.tmp"), "w"))
        os.replace(os.path.join(part_dir, f"part{part:05d}.json.tmp"), os.path.join(part_dir, f"part{part:05d}.json"))
        part += 1
        keys, vecs = [], []

    with ThreadPoolExecutor(8) as ex:
        step = 512
        for i in range(0, len(todo), step):
            group = todo[i:i + step]
            for r, sp in zip(group, ex.map(lambda r: speech_only(r["path"], r["vad"]), group)):
                if len(sp) * (len(whole) + 1) > MAX_BATCH_SAMPLES or len(whole) >= MAX_BATCH_ITEMS:
                    flush_whole()
                whole.append(sp)
                wkeys.append(r["path"])
                if len(sp) >= 2 * WINDOW:
                    for j, s in enumerate(range(0, len(sp) - WINDOW + 1, WINDOW)):
                        windows.append(sp[s:s + WINDOW])
                        wind_keys.append([r["path"], j])
                        if len(windows) >= MAX_BATCH_ITEMS:
                            flush_windows()
            flush_whole()
            flush_windows()
            save()
            rate = (i + len(group)) / (time.time() - start)
            print(f"  embedded {i + len(group)}/{len(todo)} chunks, {rate:.1f}/s, about {(len(todo) - i - len(group)) / rate / 60:.0f} min left", flush=True)
    return part_dir


def load_embeddings(part_dir):
    out = {}
    for f in sorted(os.listdir(part_dir)):
        if f.endswith(".json"):
            keys = json.load(open(os.path.join(part_dir, f)))
            vec = np.load(os.path.join(part_dir, f.replace(".json", ".npy")))
            for (p, j), v in zip(keys, vec):
                out.setdefault(p, {})[j] = v
    return out


def main():
    outdir = os.path.join(C.ARCHIVE, C.BATCH)
    plan = json.load(open(os.path.join(outdir, "plan.json"), encoding="utf8"))
    items = sorted({(c["path"], c["dur"]) for run in plan["runs"] for c in run["chunks"]})
    missing = [i for i in items if not os.path.exists(chunk_file(i[0]))]
    if missing:
        if "--allow-missing" not in sys.argv:
            print(f"STOPPED: {len(missing)} planned chunks are not downloaded", flush=True)
            return 1
        print(f"PARTIAL RUN: skipping {len(missing)} planned chunks that are not downloaded", flush=True)
        items = [i for i in items if os.path.exists(chunk_file(i[0]))]
    mpath = os.path.join(C.WORK, f"measure_{C.BATCH}.jsonl")
    results = {}
    if os.path.exists(mpath):
        for line in open(mpath, encoding="utf8"):
            try:
                r = json.loads(line)
                results[r["path"]] = r
            except ValueError:
                pass  # a line cut short by a crash is simply measured again
    todo = [i for i in items if i[0] not in results]
    print("chunks", len(items), "still to measure", len(todo), flush=True)
    start = time.time()
    with ProcessPoolExecutor(max_workers=min(14, os.cpu_count() or 4)) as ex, open(mpath, "a", encoding="utf8", newline="\n") as f:
        for i, r in enumerate(ex.map(measure, todo, chunksize=32), 1):
            results[r["path"]] = r
            f.write(json.dumps(r) + "\n")
            if i % 5000 == 0:
                f.flush()
                print(f"  measured {i}/{len(todo)}, {i / (time.time() - start):.0f}/s", flush=True)
    res = [results[p] for p, _ in items]
    errors = sum("error" in r for r in res)
    print("measure errors", errors, flush=True)
    embs = load_embeddings(embeddings(res, outdir))

    # Each stretch that could become clips is compared with its own most central chunk, and the score is saved for build.py.
    same = {"wide": [], "narrow": []}
    medoids = []
    for run in plan["runs"]:
        if run["cat"] in ("unintelligible", "no_speech"):
            continue
        for part in R.parts_of_run(run, results, speaker=False):
            ids = [c["path"] for c in part if c["path"] in embs]
            if not ids:
                continue
            E = np.stack([embs[p][-1] for p in ids])
            med = E[int(np.argmax((E @ E.T).sum(axis=1)))]
            medoids.append((run["speaker"], med))
            if len(ids) < 2:
                continue
            for p in ids:
                m = results[p]
                m["spk_sim"] = round(float(embs[p][-1] @ med), 4)
                w = [float(embs[p][j] @ med) for j in embs[p] if j >= 0]
                m["spk_sim_min_window"] = round(min(w), 4) if w else None
                same["narrow" if m["hf_share"] < C.GATE["narrow_hf"] else "wide"].append(m["spk_sim"])
    # Different-speaker scores place the threshold on evidence.
    rng = np.random.default_rng(C.SEED)
    M = np.stack([m for _, m in medoids])
    spk = np.array([s for s, _ in medoids])
    a, b = rng.integers(0, len(M), 200000), rng.integers(0, len(M), 200000)
    keep = spk[a] != spk[b]
    other = np.sum(M[a[keep]] * M[b[keep]], axis=1)
    pct = lambda v, p: round(float(np.percentile(v, p)), 3)
    summary = dict(chunks=len(res), errors=errors,
                   same_speaker={k: {p: pct(v, p) for p in [0.1, 1, 5, 25, 50]} for k, v in same.items() if v},
                   different_speaker={p: pct(other, p) for p in [50, 95, 99, 99.9]},
                   threshold_table={str(t): dict(different_speakers_wrongly_passing=round(float((other >= t).mean()), 5),
                                                 same_speaker_wide_wrongly_failing=round(float((np.array(same["wide"]) < t).mean()), 5) if same["wide"] else None,
                                                 same_speaker_narrow_wrongly_failing=round(float((np.array(same["narrow"]) < t).mean()), 5) if same["narrow"] else None)
                                    for t in [0.25, 0.3, 0.35, 0.4, 0.45, 0.5]})
    json.dump(summary, open(os.path.join(outdir, "gate_summary.json"), "w"), indent=1)
    print(json.dumps(summary), flush=True)
    with open(os.path.join(outdir, "gate.jsonl"), "w", encoding="utf8", newline="\n") as f:
        for r in sorted(results.values(), key=lambda r: r["path"]):
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print("gate complete", flush=True)


if __name__ == "__main__":
    sys.exit(main())
