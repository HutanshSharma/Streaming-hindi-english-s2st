# Write the source text next to the source audio in the dataset, so a rebuild from sources/ has the transcripts.
#
#     python write_source_text.py --dataset <dataset> --stitched <stitched build> \
#         --recordings-transcripts <delivered dataset>/sources/recordings/transcripts.jsonl
#
# Three files, one row per source file (JSON lines, UTF-8). Each sits beside the audio/ folder it describes
# (sources/<corpus>/audio/<file>):
#
#   sources/recordings/transcripts.jsonl   the team recordings: record id, its raw recording, the speaker, and what
#                                          was said, as lists of lines: hi (the verbatim Hindi), hinglish (the same
#                                          lines romanised, when there are as many) and en (the reference
#                                          translation). This file is the team's archived transcript, an input of
#                                          the pipeline (feeding_engine/import_transcripts.py reads it); it is copied
#                                          as given and checked against the records.
#   sources/hiacc/transcripts.jsonl        every HiACC file the records name: its path in the dataset, the corpus
#                                          split it came from, the corpus's own text (text_source, which writes the
#                                          English words in Latin letters), the Devanagari text the stitching stage
#                                          used (text), duration.
#   sources/indicvoices/transcripts.jsonl  every IndicVoices chunk the records name: its path in the dataset, verbatim
#                                          text, speaker, recording side, chunk index, duration, task, scenario and
#                                          the speaker fields the corpus gives (gender, age group, area, district,
#                                          state).
#
# The corpus text comes from the stitched build (hi_text/hi_text.jsonl and metadata/clip_metadata.jsonl), which took
# it from the corpora.
import argparse
import io
import json
import os
import re
import sys

CHUNK = re.compile(r"^(?P<sess>.+?)(?:_(?P<ch>\d+))?_chunk_(?P<idx>\d+)\.\w+$")
SPEAKER_FIELDS = ("gender", "age_group", "area", "district", "state")
TEAM = "team recordings"


def segments(rec):
    return rec["source"] if isinstance(rec["source"], list) else [rec["source"]]


def is_team(rec):
    return segments(rec)[0]["corpus"].startswith(TEAM)


def write_rows(path, rows):
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{len(rows)} rows: {path}")


# The team transcripts: copied byte for byte, then checked row by row against the records they describe.
def team(args, manifest):
    dst = os.path.join(args.dataset, "sources", "recordings", "transcripts.jsonl")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    data = io.open(args.recordings_transcripts, "rb").read()
    io.open(dst, "wb").write(data)
    rows = [json.loads(l) for l in data.decode("utf-8").splitlines() if l.strip()]
    records = {i: r for i, r in manifest.items() if is_team(r)}
    problems = []
    if {r["id"] for r in rows} != set(records):
        problems.append(f"rows {len(rows)}, team records {len(records)}: the ids differ")
    for row in rows:
        rec = records.get(row["id"])
        if rec is None:
            continue
        if segments(rec)[0]["source_file"] != row["source_file"]:
            problems.append(f"{row['id']}: source_file differs")
        if rec.get("speaker_id") != row.get("speaker_id"):
            problems.append(f"{row['id']}: speaker_id differs")
        if len(rec["sentences"]) != len(row["hi"]):
            problems.append(f"{row['id']}: {len(rec['sentences'])} sentences, {len(row['hi'])} Hindi lines")
        if [s["en_text"] for s in rec["sentences"]] != row.get("en"):
            problems.append(f"{row['id']}: English differs from the transcript's")
    for p in problems[:20]:
        print("  " + p)
    print(f"{len(rows)} rows: {dst} (copied; {len(problems)} differences from the records)")
    return not problems


def corpora(args, manifest):
    meta = {}
    for line in io.open(os.path.join(args.stitched, "metadata", "clip_metadata.jsonl"), encoding="utf-8"):
        m = json.loads(line)
        meta[m["id"]] = m
    hiacc, iv = {}, {}
    for line in io.open(os.path.join(args.stitched, "hi_text", "hi_text.jsonl"), encoding="utf-8"):
        h = json.loads(line)
        m = meta[h["id"]]
        corpus = {s["source_file"]: s["corpus"] for s in (m["source"] if isinstance(m["source"], list) else [m["source"]])}
        for c in h["chunks"]:
            path = c["source_file"]
            if "HiACC" in corpus[path]:
                name = os.path.basename(path)
                row = hiacc.setdefault(name, dict(file=name, source_file=f"sources/hiacc/audio/{name}", split=path.split("/")[-2],
                                                  text=c["hi_text"], text_source=c.get("text_source", ""), duration=0.0))
            else:
                g = CHUNK.match(path)
                row = iv.setdefault(path, dict(file=path, source_file=f"sources/indicvoices/audio/{path}", text=c["hi_text"],
                                               speaker_id=m["speaker_id"], recording=g["sess"],
                                               channel=g["ch"], chunk=int(g["idx"]), duration=0.0, task=m.get("task"),
                                               scenario=m.get("scenario"), **{k: m["speaker"].get(k) for k in SPEAKER_FIELDS}))
            row["duration"] = max(row["duration"], round(c["source_end"], 4))
            if row["text"] != c["hi_text"]:
                print(f"  {path}: text differs between clips")

    # only the chunks the delivered records name
    named = set()
    for rec in manifest.values():
        if is_team(rec):
            continue
        for s in segments(rec):
            named.add(os.path.basename(s["source_file"]))      # chunk and file names are unique in both corpora
    ok = True
    present = set(os.listdir(os.path.join(args.dataset, "sources", "hiacc", "audio")))
    rows = [hiacc[f] for f in sorted(hiacc) if f in named]
    missing = sorted(present - {r["file"] for r in rows})
    extra = sorted({r["file"] for r in rows} - present)
    if missing or extra:
        ok = False
        print(f"  hiacc: {len(missing)} files in sources/hiacc without text (e.g. {missing[:3]}); {len(extra)} rows without a file (e.g. {extra[:3]})")
    write_rows(os.path.join(args.dataset, "sources", "hiacc", "transcripts.jsonl"), rows)

    rows = [iv[f] for f in sorted(iv) if f in named]
    lost = sorted(n for n in named if n not in iv and n not in hiacc)
    if lost:
        ok = False
        print(f"  {len(lost)} chunks named by records but not in the stitched build (e.g. {lost[:3]})")
    os.makedirs(os.path.join(args.dataset, "sources", "indicvoices"), exist_ok=True)
    write_rows(os.path.join(args.dataset, "sources", "indicvoices", "transcripts.jsonl"), rows)
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="the dataset folder (manifest.jsonl, sources/)")
    ap.add_argument("--stitched", required=True, help="the stitched build (hi_text/, metadata/)")
    ap.add_argument("--recordings-transcripts", help="the team recordings' transcripts.jsonl to copy into the dataset")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    manifest = {}
    for line in io.open(os.path.join(args.dataset, "manifest.jsonl"), encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            manifest[r["id"]] = r
    ok = team(args, manifest) if args.recordings_transcripts else True
    ok = corpora(args, manifest) and ok
    if not ok:
        sys.exit("problems found, see above")


if __name__ == "__main__":
    main()
