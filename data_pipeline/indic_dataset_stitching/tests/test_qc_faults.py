"""Corrupts a copy of a built dataset on purpose and confirms qc.py catches each fault. A check that cannot fail proves nothing.
Usage: python tests/test_qc_faults.py <dataset_folder> <qa_folder> <validate_part_a.py> <scratch_folder>
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import wave

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np

import qc

data, qa, validator, scratch = sys.argv[1:5]
SR = 24000


def read(path):
    with wave.open(path, "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").copy()


def write(path, y, sr=SR):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(y.astype("<i2").tobytes())


def load(work):
    recs = [json.loads(l) for l in open(os.path.join(work, "d", "manifest_audio_only.jsonl"), encoding="utf8")]
    qas = [json.loads(l) for l in open(qc.C.out_path(os.path.join(work, "q"), "qa"), encoding="utf8")]
    return recs, qas


def save(work, recs, qas):
    with open(os.path.join(work, "d", "manifest_audio_only.jsonl"), "w", encoding="utf8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in recs)
    with open(qc.C.out_path(os.path.join(work, "q"), "qa"), "w", encoding="utf8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in qas)


def first_joined(recs, qas):
    by = {q["id"]: q for q in qas}
    return next(r for r in recs if by[r["id"]]["joins"]), by


def sync_hash(work, rec, qas):
    """Keeps the recorded hash in step, so the fault under test is the only thing wrong."""
    h = hashlib.sha256(open(os.path.join(work, "d", rec["audio"]), "rb").read()).hexdigest()
    next(q for q in qas if q["id"] == rec["id"])["sha256"] = h


def f_click(work, recs, qas):
    r, by = first_joined(recs, qas)
    p = os.path.join(work, "d", r["audio"])
    y = read(p)
    j = by[r["id"]]["joins"][0]
    i = int((j["start_s"] + j["pause_s"] / 2) * SR)
    y[i], y[i + 1] = 30000, -30000
    write(p, y)
    sync_hash(work, r, qas)


def f_loud_pause(work, recs, qas):
    r, by = first_joined(recs, qas)
    p = os.path.join(work, "d", r["audio"])
    y = read(p)
    j = by[r["id"]]["joins"][0]
    a, b = int(j["start_s"] * SR), int((j["start_s"] + j["pause_s"]) * SR)
    y[a:b] = np.clip(y[a - (b - a):a].astype(float) * 4, -30000, 30000).astype(np.int16)
    write(p, y)
    sync_hash(work, r, qas)


def f_sample_rate(work, recs, qas):
    p = os.path.join(work, "d", recs[0]["audio"])
    write(p, read(p), 16000)
    sync_hash(work, recs[0], qas)


def f_stereo(work, recs, qas):
    p = os.path.join(work, "d", recs[0]["audio"])
    y = read(p)
    with wave.open(p, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.repeat(y, 2).astype("<i2").tobytes())
    sync_hash(work, recs[0], qas)


def f_too_long(work, recs, qas):
    p = os.path.join(work, "d", recs[0]["audio"])
    y = np.resize(read(p), 61 * SR)
    write(p, y)
    recs[0]["duration"] = 61.0
    sync_hash(work, recs[0], qas)


def f_duplicate(work, recs, qas):
    shutil.copyfile(os.path.join(work, "d", recs[0]["audio"]), os.path.join(work, "d", recs[1]["audio"]))
    recs[1]["duration"] = recs[0]["duration"]
    sync_hash(work, recs[1], qas)


def f_changed_file(work, recs, qas):
    p = os.path.join(work, "d", recs[0]["audio"])
    y = read(p)
    y[100] = y[100] + 1
    write(p, y)


def f_bad_source(work, recs, qas):
    s = recs[0]["source"]
    (s[0] if isinstance(s, list) else s)["end"] = -1.0


def f_empty_corpus(work, recs, qas):
    s = recs[0]["source"]
    (s[0] if isinstance(s, list) else s)["corpus"] = ""


def f_two_recordings(work, recs, qas):
    r, _ = first_joined(recs, qas)
    other = next(x for x in recs if x["speaker_id"] != r["speaker_id"])
    o = other["source"][0] if isinstance(other["source"], list) else other["source"]
    r["source"][-1] = dict(o)


def f_missing_file(work, recs, qas):
    os.remove(os.path.join(work, "d", recs[0]["audio"]))


def f_silent_clip(work, recs, qas):
    p = os.path.join(work, "d", recs[0]["audio"])
    y = read(p)
    write(p, np.zeros_like(y))
    sync_hash(work, recs[0], qas)


def edit_metadata(work, change):
    p = qc.C.out_path(os.path.join(work, "q"), "metadata")
    rows = [json.loads(x) for x in open(p, encoding="utf8")]
    change(rows)
    with open(p, "w", encoding="utf8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def speech_rows(rows):
    return [r for r in rows if r["chunks"] and r["category"] not in ("unintelligible", "hiacc")]


def f_swapped_transcripts(work, recs, qas):
    def change(rows):
        a, b = speech_rows(rows)[:2]
        ta, tb = [c["text"] for c in a["chunks"]], [c["text"] for c in b["chunks"]]
        for i, c in enumerate(a["chunks"]):
            c["text"] = tb[i % len(tb)]
        for i, c in enumerate(b["chunks"]):
            c["text"] = ta[i % len(ta)]
        a["hi_text"], b["hi_text"] = " ".join(c["text"] for c in a["chunks"]), " ".join(c["text"] for c in b["chunks"])
    edit_metadata(work, change)


def f_latin_transcript(work, recs, qas):
    def change(rows):
        speech_rows(rows)[0]["hi_text"] += " hello"
    edit_metadata(work, change)


def f_digit_transcript(work, recs, qas):
    def change(rows):
        speech_rows(rows)[0]["hi_text"] += " 25"
    edit_metadata(work, change)


def f_chunk_past_end(work, recs, qas):
    def change(rows):
        r = speech_rows(rows)[0]
        r["chunks"][-1]["end"] = r["duration"] + 5
    edit_metadata(work, change)


def f_wrong_chunk_source(work, recs, qas):
    def change(rows):
        speech_rows(rows)[0]["chunks"][0]["source_file"] = "somewhere_else.flac"
    edit_metadata(work, change)


def f_missing_metadata(work, recs, qas):
    edit_metadata(work, lambda rows: rows.pop())


def f_empty_transcript(work, recs, qas):
    def change(rows):
        r = speech_rows(rows)[0]
        r["hi_text"], r["chunks"] = "", []
    edit_metadata(work, change)


def f_tag_changed_text(work, recs, qas):
    def change(rows):
        speech_rows(rows)[0]["chunks"][0]["segments"][0]["text"] += " ग़लत"
    edit_metadata(work, change)


def f_wrong_offset(work, recs, qas):
    def change(rows):
        speech_rows(rows)[0]["chunks"][-1]["offset_s"] += 1.0
    edit_metadata(work, change)


def f_missing_text_file(work, recs, qas):
    os.remove(os.path.join(work, "q", "transcripts", recs[0]["audio"].split("/")[1], recs[0]["id"] + ".txt"))


def edit_hi_text(work, change):
    p = qc.C.out_path(os.path.join(work, "q"), "hi_text_all")
    rows = [json.loads(x) for x in open(p, encoding="utf8")]
    change(rows)
    with open(p, "w", encoding="utf8", newline="\n") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def f_hi_text_differs(work, recs, qas):
    def change(rows):
        next(r for r in rows if r["chunks"])["hi_text"] += " ग़लत"
    edit_hi_text(work, change)


def f_tag_in_hi_text(work, recs, qas):
    def change(rows):
        next(r for r in rows if r["chunks"])["hi_text"] += " [repeat: हाँ हाँ]"
    edit_hi_text(work, change)


def f_hi_text_missing_clip(work, recs, qas):
    edit_hi_text(work, lambda rows: rows.pop())


def f_missing_hi_text_file(work, recs, qas):
    os.remove(os.path.join(work, "q", "hi_text", recs[0]["audio"].split("/")[1], recs[0]["id"] + ".txt"))


def f_cut_join(work, recs, qas):
    r, by = first_joined(recs, qas)
    q = by[r["id"]]
    q["hot_edges"] = 1


def f_unscored_join(work, recs, qas):
    r, by = first_joined(recs, qas)
    q = by[r["id"]]
    q["unscored_joined_chunks"] = 1


def f_low_speaker_score(work, recs, qas):
    r, by = first_joined(recs, qas)
    q = by[r["id"]]
    q["min_spk_sim"] = 0.2


FAULTS = [
    ("hi_text differs from the full record", f_hi_text_differs, "hi_text version matches"),
    ("review tag in hi_text", f_tag_in_hi_text, "no review tags in the hi_text"),
    ("clip missing from the hi_text set", f_hi_text_missing_clip, "every clip is in the hi_text set"),
    ("missing hi_text file", f_missing_hi_text_file, "every clip has its hi_text file"),
    ("a tag that changes the words", f_tag_changed_text, "tags never change the transcript"),
    ("wrong alignment offset", f_wrong_offset, "speech regions, inner pauses and offsets"),
    ("missing transcript file", f_missing_text_file, "every clip has its readable transcript file"),
    ("transcripts swapped between clips", f_swapped_transcripts, "every transcript chunk is word for word"),
    ("Latin letters in a transcript", f_latin_transcript, "no Latin letters"),
    ("digits in a transcript", f_digit_transcript, "no Latin letters"),
    ("chunk running past the end of the clip", f_chunk_past_end, "chunk times are ordered"),
    ("chunk pointing at the wrong source", f_wrong_chunk_source, "each transcript chunk points"),
    ("clip with no metadata record", f_missing_metadata, "every clip has one metadata record"),
    ("empty transcript on a speech clip", f_empty_transcript, "clip transcripts are complete"),
    ("join at a cut edge", f_cut_join, "no join touches a chunk edge"),
    ("stitched chunk with no speaker score", f_unscored_join, "every chunk in a stitched clip"),
    ("stitched clip below the speaker threshold", f_low_speaker_score, "every stitched clip clears"),
    ("click at a join", f_click, "no click at any join"),
    ("speech-level audio in a pause", f_loud_pause, "pause fill at least 6 dB"),
    ("wrong sample rate", f_sample_rate, "mono, 16-bit, 24 kHz"),
    ("stereo file", f_stereo, "mono, 16-bit, 24 kHz"),
    ("clip over 60 s", f_too_long, "clips at most 60 s"),
    ("two identical clips", f_duplicate, "no two clips are identical"),
    ("file changed after the build", f_changed_file, "files match their recorded hash"),
    ("impossible source times", f_bad_source, "source fields complete"),
    ("empty source field", f_empty_corpus, "source fields complete"),
    ("clip mixing two recordings", f_two_recordings, "every clip comes from one recording side"),
    ("missing audio file", f_missing_file, "every record has a readable WAV"),
    ("silent clip", f_silent_clip, "no empty audio"),
]

caught = 0
for name, fault, expected in FAULTS:
    work = scratch
    shutil.rmtree(work, ignore_errors=True)
    shutil.copytree(data, os.path.join(work, "d"))
    shutil.copytree(qa, os.path.join(work, "q"))
    recs, qas = load(work)
    fault(work, recs, qas)
    save(work, recs, qas)
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            res = qc.verify(os.path.join(work, "d"), os.path.join(work, "q"), validator, 0.0)[0]
            failed = [n for n, ok, _ in res if not ok]
        except Exception as e:
            failed = [f"crashed: {e!r}"]
    hit = any(n.startswith(expected) for n in failed)
    caught += hit
    print(("CAUGHT " if hit else "MISSED ") + name + " -> " + ("; ".join(failed) or "nothing failed"))
shutil.rmtree(scratch, ignore_errors=True)
# The clean dataset must pass, or the checks would be crying wolf.
with contextlib.redirect_stdout(io.StringIO()):
    clean = [n for n, ok, _ in qc.verify(data, qa, validator, 0.0)[0] if not ok]
print("clean dataset: " + ("passes" if not clean else "FAILS " + "; ".join(clean)))
print(f"{caught} of {len(FAULTS)} injected faults caught")
sys.exit(0 if caught == len(FAULTS) and not clean else 1)
