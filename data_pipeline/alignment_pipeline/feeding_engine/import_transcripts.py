# Import clips described by a transcripts.jsonl into the pipeline's input layout.
#
#     python -m feeding_engine.import_transcripts <dataset>/sources/recordings/transcripts.jsonl --data data_team
#     python main.py --data data_team --out out/team --english given
#
# The delivered dataset keeps the team recordings as sources/recordings/audio/<record id>.<ext> (the raw phone
# recordings, as recorded) and their text in sources/recordings/transcripts.jsonl, one row per recording:
#
#     {"id": "rec-017319", "source_file": "sources/recordings/audio/rec-017319.mp3", "speaker_id": "spk-001",
#      "title": "...", "hi": ["...", "..."], "hinglish": ["...", "..."], "en": ["...", "..."]}
#
# hi is the verbatim Hindi, one sentence per line; hinglish the same lines romanised (optional: it tells the aligner
# how a figure was read out); en the reference translation, line for line (optional). Each row becomes
#
#     <data>/audio/<id>.<ext>          the recording, copied unchanged
#     <data>/transcript/<id>.txt       title / speaker / source_file / translation_method + HINDI / HINGLISH / ENGLISH
#
# so the record the pipeline writes carries the row's id, speaker and source file, and its English is the row's.
# Any other set of clips with transcripts can be fed the same way: only id, source_file and hi are required.
# source_file is relative to --root (default: the dataset folder, two levels above the folder of the file).
#
# A clip that is already there with the same transcript is left alone; a different one is refused unless
# --overwrite is given.
import argparse
import glob
import io
import json
import os
import shutil
import sys

from feeding_engine.import_batches import AUDIO_EXTENSION_FOR
from preprocessor.transcript import write_transcript

SCRIPT_METHOD = ("scripted: English reference translation from the pre-written recording script, "
                 "checked manually; no machine translation")


def read_rows(path):
    rows = []
    with io.open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            for key in ("id", "source_file", "hi"):
                if not row.get(key):
                    raise SystemExit(f"{path} line {n}: no {key!r}")
            for key in ("hinglish", "en"):
                if row.get(key) and len(row[key]) != len(row["hi"]):
                    raise SystemExit(f"{path} line {n} ({row['id']}): {len(row['hi'])} hi lines but {len(row[key])} {key} lines")
            rows.append(row)
    return rows


# Returns counts {imported, unchanged}.
def import_rows(rows, root, data_dir, translation_method=SCRIPT_METHOD, corpus=None, overwrite=False):
    audio_dir, transcript_dir = os.path.join(data_dir, "audio"), os.path.join(data_dir, "transcript")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(transcript_dir, exist_ok=True)
    counts = {"imported": 0, "unchanged": 0}
    for row in rows:
        clip_id = row["id"]
        source = os.path.join(root, *row["source_file"].split("/"))
        if not os.path.isfile(source):
            raise SystemExit(f"{clip_id}: {row['source_file']} not found under {root}")
        extension = os.path.splitext(source)[1].lower()
        audio_path = os.path.join(audio_dir, clip_id + AUDIO_EXTENSION_FOR.get(extension, extension))
        transcript_path = os.path.join(transcript_dir, clip_id + ".txt")
        header = {"title": row.get("title"), "speaker": row.get("speaker_id"), "corpus": corpus,
                  "source_file": row["source_file"], "translation_method": translation_method if row.get("en") else None}

        existing_audio = glob.glob(os.path.join(glob.escape(audio_dir), clip_id + ".*"))
        temporary = transcript_path + ".new"
        write_transcript(temporary, row["hi"], row.get("en"), row.get("hinglish"), header)
        if (existing_audio or os.path.exists(transcript_path)) and not overwrite:
            same_text = os.path.exists(transcript_path) and open(temporary, "rb").read() == open(transcript_path, "rb").read()
            os.remove(temporary)
            if not same_text or [os.path.normpath(p) for p in existing_audio] != [os.path.normpath(audio_path)]:
                raise SystemExit(f"{clip_id} already exists in {data_dir} with different content; use --overwrite to replace it")
            counts["unchanged"] += 1
            continue
        for old in existing_audio:
            os.remove(old)
        os.replace(temporary, transcript_path)
        shutil.copyfile(source, audio_path)
        counts["imported"] += 1
    return counts


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.import_transcripts",
                                description="Turn a transcripts.jsonl and the recordings it names into the pipeline's input layout.")
    p.add_argument("transcripts", help="the transcripts.jsonl (one row per clip: id, source_file, hi, ...)")
    p.add_argument("--root", help="folder the source_file paths are relative to (default: two levels above the file's folder)")
    p.add_argument("--data", default="data", help="writes <data>/audio and <data>/transcript")
    p.add_argument("--ids", nargs="*", help="only these clip ids")
    p.add_argument("--limit", type=int, help="at most this many clips (for a quick test)")
    p.add_argument("--translation-method", default=SCRIPT_METHOD,
                   help="translation_method of the clips that come with English (default: the scripted wording)")
    p.add_argument("--corpus", help="source.corpus of the records (default: the pipeline's own, team recordings)")
    p.add_argument("--overwrite", action="store_true", help="replace clips that already exist with different content")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    rows = read_rows(args.transcripts)
    if args.ids:
        wanted = set(args.ids)
        rows = [r for r in rows if r["id"] in wanted]
    if args.limit:
        rows = rows[: args.limit]
    folder = os.path.dirname(os.path.abspath(args.transcripts))
    root = args.root or os.path.dirname(os.path.dirname(folder))
    counts = import_rows(rows, root, args.data, args.translation_method, args.corpus, args.overwrite)
    print(f"{len(rows)} clips from {args.transcripts}: {counts} -> {args.data}/audio, {args.data}/transcript")


if __name__ == "__main__":
    main()
