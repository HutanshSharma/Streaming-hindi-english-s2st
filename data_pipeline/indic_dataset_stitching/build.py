"""Step 4 of 5. Turns plan + saved gate results into finished clips. Uses no model and no network.

Every source of randomness is seeded (where a run is cut by the run, how a clip is rendered by its clip ID), so a
rebuild is byte-identical.
Usage: python build.py <dataset_folder> <qa_folder>                  the original build, from plan + gate results
       python build.py <dataset_folder> <qa_folder> --from-specs     re-render the clips of archive/<batch>/specs.jsonl

dataset_folder holds only the clips and their manifest (audio/<category>/, manifest_audio_only.jsonl), which is what
the alignment stage reads as audio. Everything else (text, metadata, checks) goes to qa_folder.
"""
import csv
import hashlib
import json
import os
import random
import re
import shutil
import sys
import time
import wave
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soxr

import annotate as A
import config as C
import hiacc_text as H
import rules as R
from gate import decode

SPEAKER_FIELDS = ("scenario", "gender", "age_group", "age", "area", "district", "state")
ORDER = ["scripts", "roleplay", "review", "domain", "hiacc", "unintelligible", "no_speech", "phone", "general"]


def room_tone(a, b, n, rng):
    """Synthesises n samples of the recording's own background noise by randomising the phase of its quietest frames."""
    frame = 1024
    spectra, levels = [], []
    for x in (a, b):
        if len(x) < frame * 2:
            continue
        hop = frame // 2
        count = (len(x) - frame) // hop
        fr = np.stack([x[i * hop:i * hop + frame] for i in range(count)])
        energy = np.mean(fr**2, axis=1)
        quiet = fr[energy <= np.percentile(energy, 15)]
        spectra.append(np.mean(np.abs(np.fft.rfft(quiet * np.hanning(frame), axis=1)) ** 2, axis=0))
        levels.append(np.sqrt(np.mean(quiet**2)))
    if not spectra:
        return np.zeros(n)
    power = np.mean(spectra, axis=0)
    size = max(n, frame)
    bins = size // 2 + 1
    mag = np.sqrt(np.interp(np.linspace(0, 1, bins), np.linspace(0, 1, len(power)), power))
    phase = np.array([rng.uniform(0, 2 * np.pi) for _ in range(bins)])
    y = np.fft.irfft(mag * np.exp(1j * phase), n=size)[:n]
    return y * float(np.mean(levels)) / (np.sqrt(np.mean(y**2)) + 1e-12)


def to_clips(part, cat, rng, gate):
    """Greedily fills seeded target lengths, so clip lengths spread across the test's 10 to 60 s range."""
    gap = C.PAUSE_RANGE_S[1]
    clips, cur, t = [], [], 0.0
    target = rng.uniform(*C.TARGET_RANGE_S)
    for c in part:
        d = gate[c["path"]]["samples"] / gate[c["path"]]["sr"]
        add = d + (gap if cur else 0)
        if cur and t + add > min(target, C.MAX_CLIP_S):
            clips.append(cur)
            cur, t, add = [], 0.0, d
            target = rng.uniform(*C.TARGET_RANGE_S)
        cur.append(c)
        t += add
    if cur:
        clips.append(cur)
    # A short tail joins the previous clip when it fits.
    if len(clips) >= 2:
        length = lambda ch: sum(gate[c["path"]]["samples"] / gate[c["path"]]["sr"] for c in ch) + gap * (len(ch) - 1)
        if length(clips[-1]) < C.MIN_CLIP_S[cat] and length(clips[-2]) + length(clips[-1]) + gap <= C.MAX_CLIP_S:
            last = clips.pop()
            clips[-1] = clips[-1] + last
    return clips


def make_spec(run, chunks, gate):
    h = hashlib.sha1("|".join(c["path"] for c in chunks).encode("utf8")).hexdigest()[:12]
    slim = {k: run.get(k) for k in ("cat", "corpus", "speaker", "recording", "channel", "task") + SPEAKER_FIELDS}
    return dict(id=f"{run['cat']}-{h}", kind="speech", **slim, chunks=[dict(path=c["path"], text=c["text"], **({"text_source": c["text_source"]} if "text_source" in c else {}), m={k: gate[c["path"]][k] for k in ("samples", "sr", "vad", "speech_db", "snr_db", "floor_db", "noise_db", "hf_share", "edge_start", "edge_end")} | {"spk_sim": gate[c["path"]].get("spk_sim"), "spk_sim_min_window": gate[c["path"]].get("spk_sim_min_window")}) for c in chunks])


def source_seconds(spec):
    if spec["kind"] == "no_speech":
        return sum((e - s) / 16000 for _, s, e in spec["segments"])
    total = 0.0
    n = len(spec["chunks"])
    for i, c in enumerate(spec["chunks"]):
        s, e = R.trim_bounds(c["m"], head=i > 0, tail=i < n - 1)
        total += (e - s) / c["m"]["sr"]
    return total


def write_wav(path, y):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    peak = float(np.abs(y).max()) if len(y) else 0.0
    gain = C.CLIP["peak_limit"] / peak if peak > C.CLIP["peak_limit"] else 1.0  # one gain for the whole clip, so nothing clips
    pcm = np.clip(np.round(y * gain * 32767), -32768, 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(C.TSR)
        w.writeframes(pcm.tobytes())
    return len(pcm), gain, peak


def corpus_name(spec):
    return C.IV_CORPUS if spec["corpus"] == "iv" else C.HIACC_CORPUS


def render_no_speech(spec, out):
    pieces = []
    rng = random.Random(f"{C.SEED}:{spec['id']}")
    for path, s, e in spec["segments"]:
        x, sr = decode(path)
        pieces.append(soxr.resample(x.astype(np.float64)[s:e], sr, C.TSR, quality="VHQ"))
    y = pieces[0]
    fade = int(0.02 * C.TSR)
    ramp = np.sqrt(np.sin(np.linspace(0, np.pi / 2, fade)) ** 2)
    for p in pieces[1:]:
        cross = y[-fade:] * ramp[::-1] + p[:fade] * ramp
        y = np.concatenate([y[:-fade], cross, p[fade:]])
    rel = f"audio/{spec['cat']}/{spec['id']}.wav"
    path = os.path.join(out, rel)
    n, gain, peak = write_wav(path, y)
    src = [dict(corpus=corpus_name(spec), source_file=p, start=round(s / 16000, 4), end=round(e / 16000, 4), synthetic=False) for p, s, e in spec["segments"]]
    rec = dict(id=spec["id"], audio=rel, duration=round(n / C.TSR, 3), speaker_id=spec["speaker"], source=src[0] if len(src) == 1 else src, sentences=[], hi_words=[], translation_method="pending")
    qa = dict(id=spec["id"], category=spec["cat"], task="no speech", gender=spec.get("gender"), state=spec.get("state"), joins=[], gain=round(gain, 5), bandwidth="n/a",
              min_snr_db=None, min_spk_sim=None, n_chunks=len(pieces), source_seconds=round(source_seconds(spec), 3), sha256=hashlib.sha256(open(path, "rb").read()).hexdigest())
    return rec, qa, None, None


def render(args):
    spec, out = args
    if spec["kind"] == "no_speech":
        return render_no_speech(spec, out)
    rng = random.Random(f"{C.SEED}:{spec['id']}")
    raw = []
    n_chunks = len(spec["chunks"])
    for i, c in enumerate(spec["chunks"]):
        x, sr = decode(c["path"])
        s, e = R.trim_bounds(c["m"], head=i > 0, tail=i < n_chunks - 1)
        raw.append((c, soxr.resample(x.astype(np.float64)[s:e], sr, C.TSR, quality="VHQ") if sr != C.TSR else x.astype(np.float64)[s:e], s, e, sr))
    pieces, segs, joins = [], [], []
    t = 0
    for i, (c, x, s, e, sr) in enumerate(raw):
        x = x.copy()
        if i:
            prev = pieces[-1]
            pause = int(round(rng.uniform(*C.PAUSE_RANGE_S) * C.TSR))
            fade = int(round(rng.uniform(*C.FADE_RANGE_S) * C.TSR))
            tone = room_tone(raw[i - 1][1], x, pause + 2 * fade, rng)
            ramp = np.sqrt(np.sin(np.linspace(0, np.pi / 2, fade)) ** 2)
            # Equal-power crossfade from speech into the recording's own room tone and back.
            prev[-fade:] = prev[-fade:] * ramp[::-1] + tone[:fade] * ramp
            x[:fade] = x[:fade] * ramp + tone[-fade:] * ramp[::-1]
            pieces.append(tone[fade:-fade])
            joins.append(dict(start_s=round(t / C.TSR, 3), pause_s=round(pause / C.TSR, 4), fade_s=round(fade / C.TSR, 4)))
            t += pause
        segs.append((c, t / C.TSR, (t + len(x)) / C.TSR, s / sr, e / sr))
        pieces.append(x)
        t += len(x)
    y = np.concatenate(pieces)
    # The finished clip must pass before it is kept. A failed clip is removed and the next candidate takes its place.
    for j, a, b in zip(joins, segs, segs[1:]):
        mj = R.join_metrics(y, a[2], b[1], C.TSR)
        j.update(fill_db=round(mj["fill_db"], 1), click_ratio=round(mj["click_ratio"], 3))
        if mj["click_ratio"] > C.CLIP["max_click_ratio"]:
            return None, None, "click_at_join", spec["id"]
        if mj["fill_db"] > C.CLIP["max_fill_db"]:
            return None, None, "pause_fill_too_loud", spec["id"]
    if len(y) / C.TSR > C.MAX_CLIP_S:
        return None, None, "too_long", spec["id"]
    rel = f"audio/{spec['cat']}/{spec['id']}.wav"
    path = os.path.join(out, rel)
    n, gain, peak = write_wav(path, y)
    src = [dict(corpus=corpus_name(spec), source_file=g[0]["path"], start=round(g[3], 4), end=round(g[4], 4), synthetic=False) for g in segs]
    rec = dict(id=spec["id"], audio=rel, duration=round(n / C.TSR, 3), speaker_id=spec["speaker"], source=src[0] if len(src) == 1 else src, sentences=[], hi_words=[], translation_method="pending")
    ms = [c["m"] for c in spec["chunks"]]
    sims = [v for m in ms for v in (m.get("spk_sim"), m.get("spk_sim_min_window")) if v is not None]
    qa = dict(id=spec["id"], category=spec["cat"], task=spec["task"], gender=spec.get("gender"), state=spec.get("state"), recording=spec["recording"], channel=spec["channel"],
              joins=joins, gain=round(gain, 5), bandwidth="narrow" if np.median([m["hf_share"] for m in ms]) < C.GATE["narrow_hf"] else "wide",
              min_snr_db=round(min(m["snr_db"] for m in ms), 1), min_spk_sim=round(min(sims), 3) if sims else None, n_chunks=len(ms),
              hot_edges=sum(1 for a, b in zip(ms, ms[1:]) if a["edge_end"] > C.GATE["edge_hot"] or b["edge_start"] > C.GATE["edge_hot"]),
              unscored_joined_chunks=sum(1 for m in ms if m.get("spk_sim") is None) if len(ms) > 1 else 0,
              source_seconds=round(source_seconds(spec), 3), sha256=hashlib.sha256(open(path, "rb").read()).hexdigest())
    side = dict(id=spec["id"], chunks=[dict(text=g[0]["text"], start=round(g[1], 3), end=round(g[2], 3), shift_s=round(g[1] - g[3], 4), **({"text_source": g[0]["text_source"]} if "text_source" in g[0] else {})) for g in segs])
    return rec, qa, None, side


def no_speech_specs(plan, gate):
    """Real background audio with no detected speech, cut from chunks and joined within one recording side."""
    margin = int(C.NO_SPEECH_MARGIN_S * 16000)
    least = int(C.NO_SPEECH_MIN_STRETCH_S * 16000)
    groups = {}
    for run in plan["runs"]:
        if run["cat"] in ("unintelligible", "no_speech"):
            continue
        for c in run["chunks"]:
            m = gate.get(c["path"])
            if not m or "error" in m or m["clipped"] > C.GATE["max_clipped_share"]:
                continue
            edges = [0] + [v for pair in m["vad"] for v in pair] + [m["samples"]]
            for a, b in zip(edges[::2], edges[1::2]):
                s, e = a + (margin if a else 0), b - (margin if b < m["samples"] else 0)
                if e - s >= least:
                    groups.setdefault((run["recording"], run["channel"]), dict(run=run, segs=[]))["segs"].append((c["path"], s, e))
    specs = []
    for (rec, ch), g in sorted(groups.items()):
        cur, t = [], 0.0
        out = []
        for seg in sorted(g["segs"]):
            d = (seg[2] - seg[1]) / 16000
            if t + d > C.MAX_CLIP_S:
                out.append(cur)
                cur, t = [], 0.0
            cur.append(seg)
            t += d
        if cur:
            out.append(cur)
        run = g["run"]
        for segs in out:
            if sum((e - s) / 16000 for _, s, e in segs) >= C.MIN_CLIP_S["no_speech"]:
                h = hashlib.sha1("|".join(f"{p}:{s}:{e}" for p, s, e in segs).encode("utf8")).hexdigest()[:12]
                specs.append(dict(id=f"no_speech-{h}", kind="no_speech", cat="no_speech", corpus=run["corpus"], speaker=run["speaker"], recording=rec, channel=ch, task="no speech", **{k: run.get(k) for k in SPEAKER_FIELDS}, segments=segs))
    random.Random(C.SEED).shuffle(specs)
    return specs


LABEL = {"scripts": "Payment and government scripts", "phone": "Phone call, one side", "domain": "Banking, business, legal, government talk", "general": "General speech",
         "roleplay": "Ola/Uber or Swiggy role-play", "review": "Product review", "hiacc": "HiACC code-mixed Hindi and English", "unintelligible": "Unintelligible speech", "no_speech": "No speech, background only"}
CUES = {name: re.compile(pattern) for name, (pattern, _) in C.SCORE_PATTERNS.items()}


def clip_metadata(rec, qa, side, spec, data_dir):
    """Everything known about one clip, for the stages that follow. Transcripts are the corpus's own verbatim text in playback order.
    The tags and cues read the written transcript only, so they are aids for people and never change hi_text."""
    src = rec["source"] if isinstance(rec["source"], list) else [rec["source"]]
    cat = qa["category"]
    chunks, tags, code_mix = [], Counter(), Counter()
    for c, s, k in zip(side["chunks"] if side else [], src, spec.get("chunks", [])):
        text = c["text"].replace("<unintelligible>", "[unintelligible]")
        m = k["m"]
        shift = c["shift_s"]
        segments = [dict(kind="plain", text=text)] if cat == "unintelligible" else A.annotate(text, cat == "hiacc")
        tags.update(A.counts(segments))
        if "text_source" in c:
            en, hi = H.counts(c["text_source"])
            code_mix.update(en_words=en, hi_words=hi)
        chunks.append(dict(text=text, **({"text_source": c["text_source"]} if "text_source" in c else {}), n_words=len(text.split()), start=c["start"], end=c["end"], offset_s=shift,
                           source_file=s["source_file"], source_start=s["start"], source_end=s["end"], speech=[[round(x / m["sr"] + shift, 3), round(y / m["sr"] + shift, 3)] for x, y in m["vad"]],
                           pauses_inside=A.internal_pauses(m["vad"], m["samples"], m["sr"], shift), segments=segments))
    hi_text = " ".join(c["text"] for c in chunks)
    ms = [k["m"] for k in spec.get("chunks", [])]
    with wave.open(os.path.join(data_dir, rec["audio"]), "rb") as w:
        fmt_ok = (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, C.TSR)
    checks = dict(mono_16bit_24khz=fmt_ok, within_60s=rec["duration"] <= C.MAX_CLIP_S, source_fields_complete=all(x["source_file"] and x["end"] > x["start"] for x in src),
                  no_latin_or_digits=not A.LATIN_OR_DIGIT.search(hi_text), one_speaker_similarity=qa["min_spk_sim"],
                  pauses_in_range=all(C.PAUSE_RANGE_S[0] - .001 <= j["pause_s"] <= C.PAUSE_RANGE_S[1] + .001 for j in qa["joins"]),
                  no_join_at_cut_edge=not qa.get("hot_edges"), every_joined_chunk_has_speaker_score=not qa.get("unscored_joined_chunks"))
    return dict(id=rec["id"], audio=rec["audio"], duration=rec["duration"], category=cat, type=LABEL[cat], task=spec.get("task"), scenario=spec.get("scenario"), speaker_id=rec["speaker_id"],
                speaker={k: spec.get(k) for k in SPEAKER_FIELDS if k != "scenario" and spec.get(k) is not None}, source=rec["source"], hi_text=hi_text, n_words=len(hi_text.split()),
                stage=dict(transcript="corpus verbatim", punctuation="alignment stage", word_alignment="alignment stage", sentences="alignment stage", translation="alignment stage"),
                may_start_mid_speech=bool(ms) and ms[0]["edge_start"] > C.GATE["edge_hot"], may_end_mid_speech=bool(ms) and ms[-1]["edge_end"] > C.GATE["edge_hot"],
                counts=dict(stutters=tags["stutter"], repeats=tags["repeat"], fillers=tags["filler"], exclamations=tags["exclamation"], stitched_pauses=len(qa["joins"]), pauses_inside_speech=sum(len(c["pauses_inside"]) for c in chunks)),
                cues={k: n for k, p in CUES.items() if (n := len(p.findall(hi_text)))}, **({"code_mix": dict(code_mix)} if code_mix else {}), chunks=chunks, joins=qa["joins"], checks=checks,
                quality=dict(n_chunks=qa["n_chunks"], bandwidth=qa["bandwidth"], min_snr_db=qa["min_snr_db"], min_spk_sim=qa["min_spk_sim"], gain=qa["gain"]))


def clock(t):
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def clip_text(m):
    """The same clip as a file a person can read."""
    sp = m["speaker"]
    who = ", ".join(str(sp[k]) for k in ("gender", "age_group", "age", "area", "district", "state") if k in sp)
    t = [f"Clip: {m['id']}", f"Audio: {m['audio']}", f"Type: {m['type']} ({m['task']})", f"Speaker: {m['speaker_id']}" + (f" ({who})" if who else ""),
         f"Length: {m['duration']:.1f} s, {len(m['chunks'])} chunks, {len(m['joins'])} joins", ""]
    if not m["chunks"]:
        t += ["TRANSCRIPT: empty, this clip has no speech on purpose", ""]
    else:
        t += ["TRANSCRIPT, with tags", ""]
        for i, c in enumerate(m["chunks"]):
            if i:
                j = m["joins"][i - 1]
                t.append(f"[{clock(j['start_s'])}]  [PAUSE {j['pause_s'] * 1000:.0f} ms: stitched join]")
            t.append(f"[{clock(c['start'])}]  {A.to_text(c['segments'])}")
            if "text_source" in c:
                t.append(f"          original: {c['text_source']}")
        inner = [p for c in m["chunks"] for p in c["pauses_inside"]]
        t += ["", "PAUSES INSIDE THE SPEECH, 0.3 s or longer (time known, position among the words not aligned)"]
        t += [f"  {clock(p['at_s'])}  {p['length_s']:.2f} s" for p in inner] or ["  none"]
        t += ["", "FOR ALIGNMENT, align each chunk on its own within these clip times; clip time = source time + offset"]
        t += [f"  {c['start']:.3f} to {c['end']:.3f} s  offset {c['offset_s']:+.4f}  {c['source_file']} ({c['source_start']:.3f} to {c['source_end']:.3f} s)" for c in m["chunks"]]
        flags = [x for x, on in (("may start mid-speech", m["may_start_mid_speech"]), ("may end mid-speech", m["may_end_mid_speech"])) if on]
        t += ["", "FOR TRANSLATION, translate the whole clip, because a chunk is often half a sentence", f"  Clip edges: {', '.join(flags) or 'no sign of being cut'}",
              f"  Worth checking: {', '.join(f'{k} {v}' for k, v in m['cues'].items()) or 'nothing flagged'}"]
    n = m["counts"]
    t += ["", f"COUNTS: stutters {n['stutters']}, repeats {n['repeats']}, fillers {n['fillers']}, exclamations {n['exclamations']}, stitched pauses {n['stitched_pauses']}, pauses inside speech {n['pauses_inside_speech']}",
          f"CHECKS: {json.dumps(m['checks'])}", f"Lowest SNR {m['quality']['min_snr_db']} dB, bandwidth {m['quality']['bandwidth']}, gain {m['quality']['gain']}",
          "STATUS: transcript is the corpus's verbatim text. Punctuation, word times, sentences and translation are added by the alignment stage. Tags are for people and never go into hi_text."]
    return "\n".join(t) + "\n"


def hi_text_record(m):
    """The clean version for the alignment stage: the text to use, with no tags, and what is needed to work with it."""
    return dict(id=m["id"], audio=m["audio"], duration=m["duration"], category=m["category"], speaker_id=m["speaker_id"], source=m["source"], hi_text=m["hi_text"], n_words=m["n_words"], has_speech=m["category"] != "no_speech",
                bandwidth=m["quality"]["bandwidth"], may_start_mid_speech=m["may_start_mid_speech"], may_end_mid_speech=m["may_end_mid_speech"], stage=m["stage"],
                chunks=[dict(hi_text=c["text"], **({"text_source": c["text_source"]} if "text_source" in c else {}), start=c["start"], end=c["end"], offset_s=c["offset_s"], source_file=c["source_file"], source_start=c["source_start"], source_end=c["source_end"], speech=c["speech"]) for c in m["chunks"]],
                joins=[dict(start_s=j["start_s"], pause_s=j["pause_s"]) for j in m["joins"]])


def hi_text_file(h, data_rel):
    t = [f"id: {h['id']}", f"audio: {data_rel}/{h['audio']}", f"duration: {h['duration']}", f"category: {h['category']}", f"speaker_id: {h['speaker_id']}", f"bandwidth: {h['bandwidth']}",
         "status: corpus verbatim text; punctuation and word times are added by the alignment stage", "", "HI_TEXT", h["hi_text"] if h["has_speech"] else "(empty, this clip has no speech on purpose)"]
    if h["chunks"]:
        t += ["", "CHUNKS, align each on its own; times are in the clip, in seconds"]
        for c in h["chunks"]:
            t += [f"[{c['start']:.3f} to {c['end']:.3f}]  {c['source_file']}", c["hi_text"]]
    return "\n".join(t) + "\n"


def write_per_clip(root, rows, make, **open_args):
    """One file per clip, in a folder per category. Anything left from an earlier build is removed."""
    keep = set()
    for m in rows:
        p = os.path.join(root, m["category"], m["id"] + ".txt")
        keep.add(os.path.normpath(p))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", **open_args) as f:
            f.write(make(m))
    for folder, _, files in os.walk(root):
        for f in files:
            if f.endswith(".txt") and os.path.normpath(os.path.join(folder, f)) not in keep:
                os.remove(os.path.join(folder, f))


def write_index(path, rows, data_rel):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:  # the byte mark lets Excel read Devanagari
        w = csv.writer(f)
        w.writerow(["id", "category", "duration", "audio_file", "transcript_file", "hi_text_file", "task", "speaker_id", "gender", "age_group", "age", "area", "district", "state", "n_chunks", "n_joins", "n_words", "may_start_mid_speech", "may_end_mid_speech",
                    "stutters", "repeats", "fillers", "exclamations", "pauses_inside_speech", "min_snr_db", "min_spk_sim", "bandwidth", "hi_text"])
        for m in rows:
            s, n, q = m["speaker"], m["counts"], m["quality"]
            w.writerow([m["id"], m["category"], m["duration"], f"{data_rel}/{m['audio']}", f"transcripts/{m['category']}/{m['id']}.txt", f"hi_text/{m['category']}/{m['id']}.txt", m["task"], m["speaker_id"], s.get("gender"), s.get("age_group"), s.get("age"), s.get("area"), s.get("district"), s.get("state"),
                        q["n_chunks"], len(m["joins"]), m["n_words"], m["may_start_mid_speech"], m["may_end_mid_speech"], n["stutters"], n["repeats"], n["fillers"], n["exclamations"], n["pauses_inside_speech"], q["min_snr_db"], q["min_spk_sim"], q["bandwidth"], m["hi_text"]])


def candidates(arch):
    """Loads the plan and gate results and applies every rule, giving the clips available in each category, in plan order."""
    plan = json.load(open(os.path.join(arch, "plan.json"), encoding="utf8"))
    gate = {}
    for line in open(os.path.join(arch, "gate.jsonl"), encoding="utf8"):
        r = json.loads(line)
        gate[r["path"]] = r
    # Identical audio under two names would count as two clips of the same recording.
    seen, dup = {}, 0
    for p in sorted(gate):
        m = gate[p]
        if "sha1" in m:
            if m["sha1"] in seen:
                gate[p] = dict(path=p, error="duplicate")
                dup += 1
            else:
                seen[m["sha1"]] = p
    rejects, breaks, clip_rejects, log = {}, {}, Counter(), []
    pools = {c: [] for c in ORDER}
    for run in plan["runs"]:
        cat = run["cat"]
        rng = random.Random(f"{C.SEED}:{run['recording']}:{run['channel']}:{run['chunks'][0]['path']}")
        for part in R.parts_of_run(run, gate, counters=(rejects, breaks), log=log):
            for ch in to_clips(part, cat, rng, gate):
                if cat == "phone" and sum(c["n_words"] <= 3 for c in ch) / len(ch) > C.PHONE_MAX_SHORT_SHARE:
                    clip_rejects["phone_mostly_fragments"] += 1
                    continue
                if cat == "hiacc":
                    en, hi = sum(c.get("en_words", 0) for c in ch), sum(c.get("hi_words", 0) for c in ch)
                    if hi / max(en + hi, 1) < C.MIN_HINDI_WORD_SHARE:
                        clip_rejects["hiacc_mostly_english"] += 1
                        continue
                spec = make_spec(run, ch, gate)
                if source_seconds(spec) < C.MIN_CLIP_S[cat]:
                    clip_rejects["too_short"] += 1
                    continue
                pools[cat].append(spec)
    pools["no_speech"] = no_speech_specs(plan, gate)
    return pools, dup, rejects, breaks, clip_rejects, log



# Render the clips of a specs.jsonl whose chunks are all in work/chunks, in the file's order. Used by --from-specs:
# the delivered clips are rebuilt from the dataset's own sources/ folder without the corpora, with the same
# render() and the same seeds, so the WAVs come out byte-identical. Specs with a missing chunk are skipped.
def render_specs(specs_path, data_dir):
    from fetch import chunk_file
    specs = [json.loads(l) for l in open(specs_path, encoding="utf8") if l.strip()]

    def paths(spec):
        return [c["path"] for c in spec["chunks"]] if spec["kind"] == "speech" else [p for p, _, _ in spec["segments"]]

    ready = [s for s in specs if all(os.path.exists(chunk_file(p)) for p in paths(s))]
    print(f"{len(specs)} specs in {specs_path}; {len(ready)} with every chunk present, {len(specs) - len(ready)} skipped", flush=True)
    records, qas, sides, used, fail = [], [], [], [], Counter()
    start = time.time()
    with ProcessPoolExecutor(max_workers=12) as ex:
        for i, (spec, (rec, qa, why, extra)) in enumerate(zip(ready, ex.map(render, [(s, data_dir) for s in ready], chunksize=4)), 1):
            if rec is None:
                fail[why] += 1
                continue
            records.append(rec)
            qas.append(qa)
            used.append(spec)
            sides.append(extra)
            if i % 2000 == 0 or i == len(ready):
                print(f"  rendered {i}/{len(ready)} in {(time.time() - start) / 60:.1f} min", flush=True)
    return records, qas, sides, used, fail, len(specs) - len(ready)


def main():
    argv = sys.argv[1:]
    from_specs = "--from-specs" in argv
    args = [a for a in argv if not a.startswith("--")]
    data_dir, qa_dir = args[0], args[1]
    os.makedirs(os.path.join(data_dir, "audio"), exist_ok=True)
    for key in ("metadata", "hi_text_all", "qa"):
        os.makedirs(os.path.dirname(C.out_path(qa_dir, key)), exist_ok=True)
    arch = os.path.join(C.ARCHIVE, C.BATCH)
    records, qas, sides, specs_used, render_fail = [], [], [], [], Counter()
    got_total = 0.0
    skipped = 0
    if from_specs:
        specs_path = args[2] if len(args) > 2 else os.path.join(arch, "specs.jsonl")
        records, qas, sides, specs_used, render_fail, skipped = render_specs(specs_path, data_dir)
        got_total = sum(q["source_seconds"] for q in qas if q["category"] != "no_speech")
        pools, dup, rejects, breaks, clip_rejects, log = {}, 0, {}, {}, Counter(), []
    else:
        pools, dup, rejects, breaks, clip_rejects, log = candidates(arch)
        print("pool hours", {k: round(sum(source_seconds(s) for s in v) / 3600, 2) for k, v in pools.items()}, flush=True)
        start = time.time()
        with ProcessPoolExecutor(max_workers=12) as ex:
            for cat in ORDER:
                want = (C.TARGET_SOURCE_H * 3600 - got_total) if cat == "general" else C.QUOTA_H.get(cat, 0) * 3600
                pool, got, pos = pools[cat], 0.0, 0
                while got < want and pos < len(pool):
                    batch, planned = [], got
                    while pos < len(pool) and planned < want:
                        batch.append(pool[pos])
                        planned += source_seconds(pool[pos])
                        pos += 1
                    for spec, (rec, qa, why, extra) in zip(batch, ex.map(render, [(s, data_dir) for s in batch], chunksize=4)):
                        if rec is None:
                            render_fail[why] += 1
                            continue
                        records.append(rec)
                        qas.append(qa)
                        specs_used.append(spec)
                        sides.append(extra)
                        got += qa["source_seconds"]
                if cat != "no_speech":  # cut from recordings already used, so it may not add new hours under the union rule
                    got_total += got
                print(f"{cat:15s} pool {sum(source_seconds(s) for s in pool) / 3600:7.2f} h | used {got / 3600:7.2f} h | total {got_total / 3600:7.2f} h | {(time.time() - start) / 60:.1f} min", flush=True)
    order = sorted(range(len(records)), key=lambda i: records[i]["id"])
    metadata = [clip_metadata(records[i], qas[i], sides[i], specs_used[i], data_dir) for i in order]
    data_rel = os.path.relpath(data_dir, qa_dir).replace("\\", "/")
    hi_text = [hi_text_record(m) for m in metadata]
    write_index(C.out_path(qa_dir, "index"), metadata, data_rel)
    write_per_clip(C.out_path(qa_dir, "transcripts"), metadata, clip_text, encoding="utf-8-sig", newline="\r\n")
    write_per_clip(C.out_path(qa_dir, "hi_text"), hi_text, lambda h: hi_text_file(h, data_rel), encoding="utf8", newline="\n")
    writers = [(os.path.join(data_dir, "manifest_audio_only.jsonl"), [records[i] for i in order]), (C.out_path(qa_dir, "qa"), [qas[i] for i in order]),
               (C.out_path(qa_dir, "metadata"), metadata), (C.out_path(qa_dir, "hi_text_all"), hi_text), (C.out_path(qa_dir, "rejected"), log)]
    if not from_specs:  # the archived specs are the record of the selection; a re-render must not rewrite them
        writers.append((os.path.join(arch, "specs.jsonl"), [specs_used[i] for i in order]))
    for path, rows in writers:
        with open(path, "w", encoding="utf8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    keep = {os.path.normpath(os.path.join(data_dir, r["audio"])) for r in records}
    stale = [os.path.join(d, f) for d, _, fs in os.walk(os.path.join(data_dir, "audio")) for f in fs if os.path.normpath(os.path.join(d, f)) not in keep]
    for f in stale:
        os.remove(f)
    stats = dict(records=len(records), source_hours_sum=round(got_total / 3600, 3), wav_hours=round(sum(r["duration"] for r in records) / 3600, 3),
                 duplicate_chunks=dup, chunk_rejects=rejects, join_breaks=breaks, clip_rejects=dict(clip_rejects), render_rejects=dict(render_fail), stale_removed=len(stale),
                 pool_hours={k: round(sum(source_seconds(s) for s in v) / 3600, 2) for k, v in pools.items()},
                 **({"from_specs": True, "specs_skipped_missing_chunks": skipped} if from_specs else {}))
    json.dump(stats, open(C.out_path(qa_dir, "stats"), "w"), indent=1)
    print(json.dumps(stats), flush=True)
    print("build complete", flush=True)


if __name__ == "__main__":
    sys.exit(main())
