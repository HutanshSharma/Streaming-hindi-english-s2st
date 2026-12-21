"""Step 5 of 5. Independently verifies the finished dataset from the files on disk and writes QC_REPORT.md.

Nothing here trusts build.py: it reopens the WAVs and recomputes what it can. Exit code 0 means every hard check passed.
Usage: python qc.py <dataset_folder> <qa_folder> <validate_part_a.py> [--rebuild N] [--target-hours H]
"""
import argparse
import csv
import hashlib
import html
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import wave
from collections import Counter, defaultdict

import numpy as np

import build as B
import config as C
import hiacc_text as H
import rules as R


def union_hours(records):
    iv = defaultdict(list)
    for r in records:
        for s in r["source"] if isinstance(r["source"], list) else [r["source"]]:
            iv[(s["corpus"], s["source_file"])].append((s["start"], s["end"]))
    total = 0.0
    for spans in iv.values():
        spans.sort()
        a, b = spans[0]
        for s, e in spans[1:]:
            if s > b:
                total += b - a
                a, b = s, e
            else:
                b = max(b, e)
        total += b - a
    return total / 3600


def recording_side(path):
    m = re.match(r"^(.+?)(?:_(\d+))?_chunk_\d+\.\w+$", path)
    if m:
        return m.group(1), m.group(2)
    m = re.search(r"/(AD\d\d)\d+[^/\d]*\.wav$", path)  # one HiACC file has a stray character in its name: AD31019`.wav
    return (m.group(1), None) if m else (path, None)


_corpus = {}


def corpus_text():
    """Every transcript as the corpora give it, read fresh from their own files so a mistake in the plan or build cannot hide here."""
    if not _corpus:
        import glob

        import pyarrow.parquet as pq

        norm = lambda t: unicodedata.normalize("NFC", re.sub(r"\s+", " ", t or "").strip())
        for f in glob.glob(C.IV_META + "/train-*.parquet"):
            for r in pq.read_table(f, columns=["audio_filepath", "verbatim"]).to_pylist():
                _corpus[r["audio_filepath"]["path"]] = norm(r["verbatim"])
        for name, d in H.load(C.HIACC_META).items():
            _corpus[name] = d["text"]
    return _corpus


def check_metadata(data_dir, qa_dir, recs, check):
    path = C.out_path(qa_dir, "metadata")
    meta = {m["id"]: m for m in map(json.loads, open(path, encoding="utf8"))} if os.path.exists(path) else {}
    check("every clip has one metadata record and no record is unlisted", set(meta) == {r["id"] for r in recs}, f"{len(meta)} records for {len(recs)} clips")
    corpus = corpus_text()
    bad = Counter()
    for r in recs:
        m = meta.get(r["id"])
        if not m:
            continue
        if (m["audio"], m["duration"], m["speaker_id"], m["source"]) != (r["audio"], r["duration"], r["speaker_id"], r["source"]):
            bad["differs_from_manifest"] += 1
        src = r["source"] if isinstance(r["source"], list) else [r["source"]]
        chunks = m["chunks"]
        if m["category"] != "no_speech" and len(chunks) != len(src):
            bad["chunk_count"] += 1
        for c, s in zip(chunks, src):
            if (c["source_file"], c["source_start"], c["source_end"]) != (s["source_file"], s["start"], s["end"]):
                bad["chunk_source"] += 1
        prev = 0.0
        for c in chunks:
            if c["start"] < prev - 0.002 or c["end"] <= c["start"] or c["end"] > r["duration"] + 0.002:
                bad["chunk_times"] += 1
            prev = c["end"]
        for a, b, j in zip(chunks, chunks[1:], m["joins"]):
            if abs(b["start"] - a["end"] - j["pause_s"]) > 0.003:
                bad["chunk_times_vs_join"] += 1
        for c in chunks:
            if " ".join(x["text"] for x in c["segments"]) != c["text"]:
                bad["tags_changed_text"] += 1
            if any(a < c["start"] - 0.002 or b > c["end"] + 0.002 or b <= a for a, b in c["speech"]):
                bad["speech_outside_chunk"] += 1
            if any(not c["start"] <= p["at_s"] <= c["end"] for p in c["pauses_inside"]):
                bad["pause_outside_chunk"] += 1
            if abs(c["start"] - c["offset_s"] - c["source_start"]) > 0.002 or abs((c["end"] - c["start"]) - (c["source_end"] - c["source_start"])) > 0.002:
                bad["offset_wrong"] += 1
        t = os.path.join(C.out_path(qa_dir, "transcripts"), m["category"], m["id"] + ".txt")
        if not os.path.exists(t) or (m["hi_text"] and not all(x["text"] in open(t, encoding="utf-8-sig").read() for c in chunks[:1] for x in c["segments"])):
            bad["text_file_missing_or_wrong"] += 1
        if m["hi_text"] != " ".join(c["text"] for c in chunks):
            bad["text_differs_from_chunks"] += 1
        if m["category"] == "no_speech":
            bad["text_on_no_speech_clip"] += bool(m["hi_text"].strip())
        elif not m["hi_text"].strip():
            bad["empty_transcript"] += 1
        plain = m["hi_text"].replace("[unintelligible]", " ")
        if any(ch.isalpha() and "LATIN" in unicodedata.name(ch, "") for ch in plain):
            bad["latin_in_transcript"] += 1
        if any(ch.isnumeric() for ch in plain):
            bad["digits_in_transcript"] += 1
        if re.search(r"[<>\[\]{}]", plain):
            bad["tag_in_transcript"] += 1
        for c in chunks:
            key = c["source_file"].rsplit("/", 1)[-1] if c["source_file"].startswith("Corpus/") else c["source_file"]
            said = c.get("text_source", c["text"]).replace("[unintelligible]", "<unintelligible>")
            if corpus.get(key) != said:
                bad["transcript_differs_from_corpus"] += 1
    check("metadata agrees with the manifest (audio, duration, speaker, source)", not bad["differs_from_manifest"], f"{bad['differs_from_manifest']} differ")
    check("each transcript chunk points at its own source segment", not bad["chunk_count"] and not bad["chunk_source"], f"{bad['chunk_count']} wrong counts, {bad['chunk_source']} wrong sources")
    check("chunk times are ordered, inside the clip, and match the recorded pauses", not bad["chunk_times"] and not bad["chunk_times_vs_join"], f"{bad['chunk_times']} out of range, {bad['chunk_times_vs_join']} off")
    check("tags never change the transcript", not bad["tags_changed_text"], f"{bad['tags_changed_text']} changed")
    check("speech regions, inner pauses and offsets are consistent with each chunk", not bad["speech_outside_chunk"] and not bad["pause_outside_chunk"] and not bad["offset_wrong"], f"{bad['speech_outside_chunk']} speech, {bad['pause_outside_chunk']} pauses, {bad['offset_wrong']} offsets")
    check("every clip has its readable transcript file", not bad["text_file_missing_or_wrong"], f"{bad['text_file_missing_or_wrong']} missing or wrong")
    check("every transcript chunk is word for word what the corpus says", not bad["transcript_differs_from_corpus"], f"{bad['transcript_differs_from_corpus']} differ")
    check("clip transcripts are complete, and empty only for no-speech clips", not bad["text_differs_from_chunks"] and not bad["empty_transcript"] and not bad["text_on_no_speech_clip"], f"{bad['empty_transcript']} empty, {bad['text_differs_from_chunks']} differ from their chunks, {bad['text_on_no_speech_clip']} text on no-speech")
    check("no Latin letters, digits or stray tags in transcripts (PS section 3)", not bad["latin_in_transcript"] and not bad["digits_in_transcript"] and not bad["tag_in_transcript"], f"{bad['latin_in_transcript']} Latin, {bad['digits_in_transcript']} digits, {bad['tag_in_transcript']} tags")
    check_hi_text(qa_dir, meta, check)


def check_hi_text(qa_dir, meta, check):
    """The clean version must say exactly what the full record says, with no review tags, because the alignment stage will trust it."""
    path = C.out_path(qa_dir, "hi_text_all")
    rows = {h["id"]: h for h in map(json.loads, open(path, encoding="utf8"))} if os.path.exists(path) else {}
    bad = Counter()
    for i, m in meta.items():
        h = rows.get(i)
        if h is None:
            bad["missing"] += 1
            continue
        if h["hi_text"] != m["hi_text"] or [c["hi_text"] for c in h["chunks"]] != [c["text"] for c in m["chunks"]]:
            bad["differs"] += 1
        if [(c["start"], c["end"], c["offset_s"], c["source_file"]) for c in h["chunks"]] != [(c["start"], c["end"], c["offset_s"], c["source_file"]) for c in m["chunks"]] or h["audio"] != m["audio"]:
            bad["details_differ"] += 1
        if re.search(r"\[(?:repeat|stutter|filler|exclamation|PAUSE)\b", h["hi_text"]):
            bad["review_tag"] += 1
        p = os.path.join(C.out_path(qa_dir, "hi_text"), m["category"], i + ".txt")
        if not os.path.exists(p) or h["hi_text"] not in open(p, encoding="utf8").read():
            bad["file"] += 1
    check("every clip is in the hi_text set, and nothing extra", not bad["missing"] and len(rows) == len(meta), f"{bad['missing']} missing, {len(rows)} records")
    check("hi_text version matches the full record exactly", not bad["differs"] and not bad["details_differ"], f"{bad['differs']} text, {bad['details_differ']} details")
    check("no review tags in the hi_text version", not bad["review_tag"], f"{bad['review_tag']} found")
    check("every clip has its hi_text file with the right text", not bad["file"], f"{bad['file']} missing or wrong")


def verify(data_dir, qa_dir, validator, target, gate_path=None, rebuild=0, specs_path=None):
    recs = [json.loads(l) for l in open(os.path.join(data_dir, "manifest_audio_only.jsonl"), encoding="utf8")]
    qas = {q["id"]: q for q in map(json.loads, open(C.out_path(qa_dir, "qa"), encoding="utf8"))}
    res = []

    def check(name, ok, detail=""):
        res.append((name, bool(ok), str(detail)))
        print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail != "" else ""), flush=True)

    bad = Counter()
    durs, shas = [], Counter()
    joins = []
    for r in recs:
        p = os.path.join(data_dir, r["audio"])
        if not os.path.exists(p):
            bad["missing"] += 1
            continue
        try:
            with wave.open(p, "rb") as w:
                ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
                y = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64) / 32768
        except wave.Error:
            bad["unreadable"] += 1
            continue
        if (ch, sw, sr) != (1, 2, C.TSR):
            bad["format"] += 1
        if abs(n / max(sr, 1) - r["duration"]) > 0.002:
            bad["duration_field"] += 1
        if n / max(sr, 1) > C.MAX_CLIP_S:
            bad["over_60s"] += 1
        if len(y) == 0 or np.abs(y).max() == 0:
            bad["empty_audio"] += 1
        elif np.abs(y).max() >= 0.999:
            bad["full_scale"] += 1
        digest = hashlib.sha256(open(p, "rb").read()).hexdigest()
        shas[digest] += 1
        q = qas.get(r["id"])
        if q is None:
            bad["no_qa_record"] += 1
        elif q["sha256"] != digest:
            bad["sha_mismatch"] += 1
        durs.append(n / max(sr, 1))
        src = r["source"] if isinstance(r["source"], list) else [r["source"]]
        for s in src:
            if not all(s.get(k) not in (None, "") for k in ("corpus", "source_file", "start", "end", "synthetic")):
                bad["source_empty_field"] += 1
            elif s["end"] <= s["start"] or s["start"] < 0:
                bad["source_times"] += 1
        if len({recording_side(s["source_file"]) for s in src}) != 1:
            bad["segments_from_different_recording_sides"] += 1
        if q and q["joins"]:
            bad["join_at_cut_edge"] += q.get("hot_edges", 0)
            bad["joined_chunk_without_speaker_score"] += q.get("unscored_joined_chunks", 0)
            if q.get("min_spk_sim") is None or q["min_spk_sim"] < C.GATE["speaker_min_sim"]:
                bad["stitched_clip_low_speaker_score"] += 1
        if q and sr == C.TSR:
            for j in q["joins"]:
                a, b = j["start_s"], j["start_s"] + j["pause_s"]
                if not C.PAUSE_RANGE_S[0] - 0.001 <= j["pause_s"] <= C.PAUSE_RANGE_S[1] + 0.001:
                    bad["pause_out_of_range"] += 1
                m = R.join_metrics(y, a, b, sr)
                joins.append((m["fill_db"], m["click_ratio"]))
    audio_on_disk = sum(len(fs) for _, _, fs in os.walk(os.path.join(data_dir, "audio")))
    check("every record has a readable WAV and no WAV is unlisted", not bad["missing"] and not bad["unreadable"] and audio_on_disk == len(recs), f"{len(recs)} records, {audio_on_disk} files")
    check("mono, 16-bit, 24 kHz (PS section 3)", not bad["format"], f"{bad['format']} wrong")
    check("clips at most 60 s (PS section 3)", not bad["over_60s"], f"longest {max(durs):.2f} s")
    check("duration field matches the audio", not bad["duration_field"], f"{bad['duration_field']} wrong")
    check("no empty audio and nothing at full scale", not bad["empty_audio"] and not bad["full_scale"], f"{bad['empty_audio']} empty, {bad['full_scale']} at full scale")
    check("files match their recorded hash", not bad["sha_mismatch"] and not bad["no_qa_record"], f"{bad['sha_mismatch']} differ")
    check("no two clips are identical", all(v == 1 for v in shas.values()), f"{sum(v - 1 for v in shas.values())} duplicates")
    check("source fields complete with valid times (PS section 5.2)", not bad["source_empty_field"] and not bad["source_times"], f"{bad['source_empty_field']} empty, {bad['source_times']} invalid")
    check("every clip comes from one recording side, so one speaker (PS section 5.2)", not bad["segments_from_different_recording_sides"], f"{bad['segments_from_different_recording_sides']} mixed")
    check("no join touches a chunk edge that looks cut", not bad["join_at_cut_edge"], f"{bad['join_at_cut_edge']} found")
    check("every chunk in a stitched clip has a speaker score", not bad["joined_chunk_without_speaker_score"], f"{bad['joined_chunk_without_speaker_score']} without one")
    check("every stitched clip clears the speaker threshold", not bad["stitched_clip_low_speaker_score"], f"{bad['stitched_clip_low_speaker_score']} below {C.GATE['speaker_min_sim']}")
    check("every stitched pause is 150 to 400 ms", not bad["pause_out_of_range"], f"{bad['pause_out_of_range']} outside, over {len(joins)} joins")
    J = np.array(joins) if joins else np.zeros((1, 2))
    check("no click at any join (largest jump under 3x normal speech)", (J[:, 1] <= C.CLIP["max_click_ratio"]).all(), f"median {np.median(J[:, 1]):.2f}, worst {J[:, 1].max():.2f}")
    check("pause fill at least 6 dB below nearby speech", (J[:, 0] <= C.CLIP["max_fill_db"]).all(), f"median {np.median(J[:, 0]):.1f} dB, loudest {J[:, 0].max():.1f} dB")
    check_metadata(data_dir, qa_dir, recs, check)
    hours = union_hours(recs)
    check("hours by the PS rule (union of source intervals) under the 200 h cap", hours <= 200, f"{hours:.2f} h")
    check(f"reaches the {target:g} h target", hours >= target * 0.995, f"{hours:.2f} h")
    cats = Counter(q["category"] for q in qas.values())
    check("includes no-speech or unintelligible clips, as Sarvam advised", cats["no_speech"] + cats["unintelligible"] > 0, f"{cats['no_speech']} no-speech, {cats['unintelligible']} unintelligible")
    p = subprocess.run([sys.executable, "-X", "utf8", validator, os.path.join(data_dir, "manifest_audio_only.jsonl")], capture_output=True, text=True, encoding="utf8")
    check("official Sarvam validator: audio, duration and source fields", p.returncode == 0, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-200:])
    if rebuild and specs_path:
        specs = {s["id"]: s for s in map(json.loads, open(specs_path, encoding="utf8"))}
        ids = sorted(specs)
        random.Random(C.SEED).shuffle(ids)
        ids = ids[:rebuild]
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "audio"))
            same = 0
            for i in ids:
                B.render((specs[i], td))
                a = hashlib.sha256(open(os.path.join(td, "audio", specs[i]["cat"], i + ".wav"), "rb").read()).hexdigest()
                same += a == qas[i]["sha256"]
        check("fresh rebuild is byte-identical (PS section 3)", same == len(ids), f"{same} of {len(ids)} clips")
    return res, recs, qas, hours, np.array(durs), J, p.stdout


def listening_page(qa_dir, data_dir, recs, qas):
    """Fifty random clips measure overall quality; fifty riskiest clips look where a fault is most likely."""
    ids = sorted(qas)
    rng = random.Random(C.SEED)
    rand = rng.sample(ids, min(50, len(ids)))
    rest = [i for i in ids if i not in set(rand) and qas[i]["joins"]]

    def risk(i):
        q = qas[i]
        sim = q["min_spk_sim"] if q["min_spk_sim"] is not None else 1
        loud = max((j["fill_db"] for j in q["joins"]), default=-40)
        return (1 - sim) * 2 + q.get("hot_edges", 0) / max(len(q["joins"]), 1) + max(0.0, (20 - (q["min_snr_db"] or 40)) / 20) + max(0.0, (loud + 20) / 20)

    risky = sorted(rest, key=lambda i: (-risk(i), i))[:50]
    path = C.out_path(qa_dir, "metadata")
    meta = {m["id"]: m for m in map(json.loads, open(path, encoding="utf8"))} if os.path.exists(path) else {}
    audio_rel = os.path.relpath(os.path.join(data_dir, "audio"), os.path.dirname(C.out_path(qa_dir, "listen"))).replace("\\", "/")
    rows, sections = [], []
    for label, group in (("Random sample", rand), ("Riskiest clips", risky)):
        sections.append(f"<h2>{label} ({len(group)})</h2>")
        for i in group:
            q = qas[i]
            rows.append(dict(group=label, id=i, category=q["category"], joins=len(q["joins"]), speaker_similarity=q["min_spk_sim"], lowest_snr_db=q["min_snr_db"], verdict_pass_fail="", notes=""))
            btn = "".join(f'<button data-t="{max(0, j["start_s"] - 1.2):.2f}">Join {n + 1}</button>' for n, j in enumerate(q["joins"]))
            sections.append(f'<section><h3>{html.escape(i)}</h3><p class="m">{html.escape(str(q["task"]))} · {len(q["joins"])} joins · speaker similarity {q["min_spk_sim"]} · lowest SNR {q["min_snr_db"]} dB</p><p lang="hi">{html.escape(meta[i]["hi_text"]) if i in meta else ""}</p>'
                            f'<audio controls preload="none" src="{audio_rel}/{q["category"]}/{html.escape(i)}.wav"></audio><div>{btn}</div></section>')
    with open(C.out_path(qa_dir, "sheet"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    page = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Listening Check</title><style>'
            ":root{color-scheme:light dark;--bg:#fff;--fg:#1a1a1a;--mute:#666;--line:#ddd}@media(prefers-color-scheme:dark){:root{--bg:#161616;--fg:#eee;--mute:#aaa;--line:#3a3a3a}}"
            "body{background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,sans-serif;max-width:820px;margin:0 auto;padding:16px}section{border-top:1px solid var(--line);padding:12px 0}h3{margin:0;font-size:1em}"
            ".m{color:var(--mute);font-size:.88em}audio{width:100%}button{margin:4px 4px 0 0;padding:3px 8px;font:inherit;font-size:.82em}</style><h1>Listening check</h1>"
            "<p>Each Join button starts just before that join. Listen for clicks, odd pauses, a second voice, a cut-off word, or a transcript that does not match the audio. Record pass or fail in listening_sheet.csv.</p>"
            + "".join(sections) + "<script>document.querySelectorAll('section').forEach(s=>{const a=s.querySelector('audio');s.querySelectorAll('button').forEach(b=>b.onclick=()=>{a.currentTime=+b.dataset.t;a.play()})})</script></html>")
    open(C.out_path(qa_dir, "listen"), "w", encoding="utf8").write(page)


def report(path, res, recs, qas, hours, durs, J, stats, summary, validator_out):
    by = defaultdict(lambda: dict(clips=0, sec=0.0, spk=set()))
    spk = {r["id"]: r["speaker_id"] for r in recs}
    for q in qas.values():
        b = by[q["category"]]
        b["clips"] += 1
        b["sec"] += q["source_seconds"]
        b["spk"].add(spk[q["id"]])
    L = ["# Part A audio: quality report", "", f"**Hours (PS rule, union of source intervals): {hours:.2f}** · WAV length {sum(durs) / 3600:.2f} h · {len(recs)} clips · {len(set(spk.values()))} speakers · {sum(os.path.getsize(p) if False else 0 for p in []) or ''}".rstrip(" ·"), "",
         "## Hard checks", "", "| Result | Check | Detail |", "| --- | --- | --- |"]
    L += [f"| {'PASS' if ok else '**FAIL**'} | {n} | {d} |" for n, ok, d in res]
    L += ["", "## Contents", "", "| Category | Clips | Hours | Speakers |", "| --- | --- | ---: | ---: |"]
    L += [f"| {k} | {v['clips']} | {v['sec'] / 3600:.2f} | {len(v['spk'])} |" for k, v in sorted(by.items(), key=lambda kv: -kv[1]["sec"])]
    edges = [0, 10, 20, 30, 40, 50, 60.01]
    hist, _ = np.histogram(durs, edges)
    L += ["", "## Clip length", "", "| Seconds | Clips |", "| --- | ---: |"] + [f"| {edges[i]:.0f} to {edges[i + 1]:.0f} | {hist[i]} |" for i in range(len(hist))]
    gender = Counter(q.get("gender") for q in qas.values())
    band = Counter(q["bandwidth"] for q in qas.values())
    L += ["", "## Diversity", "", f"- Gender by clip: {dict(gender)}", f"- Bandwidth by clip: {dict(band)}", f"- States: {len({q.get('state') for q in qas.values()} - {None})}", "",
          "## What the gates removed", "", f"- Chunks rejected: {stats['chunk_rejects']}", f"- Joins refused, clip split instead: {stats['join_breaks']}", f"- Clips rejected before rendering: {stats['clip_rejects']}",
          f"- Clips rejected after rendering: {stats['render_rejects']}", f"- Duplicate chunks removed: {stats['duplicate_chunks']}", f"- Candidate hours per category: {stats['pool_hours']}", "",
          "## Speaker check evidence", "", "```json", json.dumps(summary.get("threshold_table", {}), indent=1), "```", "", "## Not checked here", "",
          "Transcripts in `clip_metadata.jsonl` are the corpus's own verbatim text, checked word for word against the corpus but not against the audio by a speech recogniser. Punctuation is added by the alignment stage.",
          "Word timing and translations come at a later stage, so `manifest_audio_only.jsonl` uses the validator's empty form for them and is not the final manifest.",
          "No model checks that a clip's words make sense across a join, so topic jumps are only found by listening."]
    open(path, "w", encoding="utf8").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data_dir")
    ap.add_argument("qa_dir")
    ap.add_argument("validator")
    ap.add_argument("--rebuild", type=int, default=300)
    ap.add_argument("--target-hours", type=float, default=C.TARGET_SOURCE_H)
    a = ap.parse_args()
    arch = os.path.join(C.ARCHIVE, C.BATCH)
    res, recs, qas, hours, durs, J, out = verify(a.data_dir, a.qa_dir, a.validator, a.target_hours, rebuild=a.rebuild, specs_path=os.path.join(arch, "specs.jsonl"))
    stats = json.load(open(C.out_path(a.qa_dir, "stats")))
    summary = json.load(open(os.path.join(arch, "gate_summary.json")))
    report(C.out_path(a.qa_dir, "report"), res, recs, qas, hours, durs, J, stats, summary, out)
    listening_page(a.qa_dir, a.data_dir, recs, qas)
    failed = [n for n, ok, _ in res if not ok]
    print("\nFAILED: " + "; ".join(failed) if failed else "\nALL HARD CHECKS PASSED", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
