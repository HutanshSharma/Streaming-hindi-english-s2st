# Import the stitched clips into <data>/audio + <data>/transcript. The source is the stitched build: the folder
# ../indic_dataset_stitching/build.py writes, or a zip of it. It was called part_a_final when the dataset was
# made, which is why the transcripts carry "origin: part_a_final/<category>".
#
#     python -m feeding_engine.import_stitched <stitched build> --data <data>
#     python -m feeding_engine.import_stitched <stitched build> --categories domain phone --limit 50
#
# The build is ready-made clips: each WAV is up to 60 s, stitched from consecutive source
# recordings (IndicVoices, HiACC) with short pauses between them, already mono 16-bit
# 24 kHz. The importer keeps three things of the build:
#
# - The WAVs are copied byte for byte. The pipeline passes a file that is already in the
#   dataset format straight through, so hashes and the build's rebuild check stay valid.
# - Each chunk's place in the clip and its source interval go into the transcript's
#   SEGMENTS section. The aligner then places every chunk's words inside that chunk (no
#   word in a stitched pause), and the record's source lists every piece, which is how
#   unique hours are counted.
# - The Hindi is the corpus's verbatim text, without the review tags. It has no
#   punctuation yet: the whole clip is one HINDI line until preprocessor.punctuation splits
#   it into sentences.
#
# no_speech clips (empty text) get "speech: none" and unintelligible ones "speech:
# unintelligible"; their records have empty sentences and hi_words, as Sarvam accepts.
import argparse
import json
import os
import shutil
import sys
import zipfile

from preprocessor.text import tokenize
from preprocessor.transcript import read_transcript, segment_line, write_transcript

UNINTELLIGIBLE = "[unintelligible]"


# The stitched build as a folder or a zip, read the same way.
class Build:
    def __init__(self, path):
        self.zip = zipfile.ZipFile(path) if zipfile.is_zipfile(path) else None
        if self.zip:
            roots = {n.split("/", 1)[0] for n in self.zip.namelist()}
            self.prefix = next(r for r in roots if f"{r}/hi_text/hi_text.jsonl" in self.zip.namelist()) + "/"
        elif os.path.isfile(os.path.join(path, "hi_text", "hi_text.jsonl")):
            self.root = path
        else:
            raise SystemExit(f"{path}: not a part_a_final folder or zip (no hi_text/hi_text.jsonl)")

    def records(self):
        if self.zip:
            with self.zip.open(self.prefix + "hi_text/hi_text.jsonl") as f:
                for line in f:
                    if line.strip():
                        yield json.loads(line)
        else:
            with open(os.path.join(self.root, "hi_text", "hi_text.jsonl"), encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        yield json.loads(line)

    # Copy dataset/<relative> to target; returns its size. Written to a temporary name first.
    def copy_audio(self, relative, target):
        temporary = target + ".tmp"
        if self.zip:
            with self.zip.open(self.prefix + "dataset/" + relative) as src, open(temporary, "wb") as dst:
                shutil.copyfileobj(src, dst, 1 << 20)
        else:
            shutil.copyfile(os.path.join(self.root, "dataset", relative), temporary)
        os.replace(temporary, target)
        return os.path.getsize(target)


# no_speech clips list their source pieces but no chunks. Nothing is aligned in them, so the
# pieces are laid end to end; their clip times only keep the SEGMENTS format, the source
# intervals (what counts for hours) are exact.
def _chunks_from_sources(sources, duration):
    chunks, t = [], 0.0
    for s in sources:
        end = min(round(t + s["end"] - s["start"], 3), duration)
        chunks.append({"start": round(t, 3), "end": max(end, round(t, 3) + 0.001), "hi_text": "",
                       "source_file": s["source_file"], "source_start": s["start"], "source_end": s["end"]})
        t = end
    return chunks


# (header, hindi lines, segments) for one hi_text.jsonl record.
def transcript_for(rec):
    sources = rec["source"] if isinstance(rec["source"], list) else [rec["source"]]
    chunks = rec.get("chunks") or _chunks_from_sources(sources, rec["duration"])
    if len(sources) != len(chunks) or any(s["source_file"] != c["source_file"] for s, c in zip(sources, chunks)):
        raise ValueError(f"{rec['id']}: source list and chunks do not match")
    corpora = {s["corpus"] for s in sources}
    if len(corpora) != 1:
        raise ValueError(f"{rec['id']}: chunks from several corpora {sorted(corpora)}")

    text = " ".join(rec.get("hi_text", "").split())
    only_tags = bool(text) and not text.replace(UNINTELLIGIBLE, "").strip()      # one tag, or several in a row
    if UNINTELLIGIBLE in text and not only_tags:
        raise ValueError(f"{rec['id']}: an [unintelligible] tag inside spoken text; decide by hand how to transcribe it")
    speech = "unintelligible" if only_tags else "none" if not text or not rec.get("has_speech", True) else ""
    segments = []
    for c in chunks:
        chunk_text = c.get("hi_text", "") if not speech else ""
        segments.append({"start": c["start"], "end": c["end"], "n_words": len(tokenize(chunk_text)),
                         "source_file": c["source_file"], "source_start": c["source_start"], "source_end": c["source_end"]})
    if not speech and sum(s["n_words"] for s in segments) != len(tokenize(text)):
        raise ValueError(f"{rec['id']}: chunk word counts do not add up to the clip's hi_text")
    header = {"title": rec.get("category"), "speaker": rec.get("speaker_id"), "corpus": corpora.pop(),
              "origin": f"part_a_final/{rec.get('category')}", "speech": speech}
    return header, ([text] if not speech else []), segments


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.import_stitched",
                                description="Import the stitched Part A build (part_a_final, folder or zip) into data/audio + data/transcript.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("source", help="part_a_final folder or zip")
    p.add_argument("--data", default="data", help="writes <data>/audio and <data>/transcript")
    p.add_argument("--categories", nargs="*", help="only these categories (default: all)")
    p.add_argument("--ids", nargs="*", help="only these clip ids")
    p.add_argument("--limit", type=int, help="at most this many clips per category (for a quick test)")
    p.add_argument("--overwrite", action="store_true", help="replace transcripts that differ")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")

    build = Build(args.source)
    audio_dir, transcript_dir = os.path.join(args.data, "audio"), os.path.join(args.data, "transcript")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(transcript_dir, exist_ok=True)
    per_category, written, kept, problems = {}, 0, 0, []
    wanted = set(args.ids) if args.ids else None
    for rec in build.records():
        category = rec.get("category")
        if args.categories and category not in args.categories or wanted and rec["id"] not in wanted:
            continue
        if args.limit and per_category.get(category, 0) >= args.limit:
            continue
        per_category[category] = per_category.get(category, 0) + 1
        try:
            header, hindi, segments = transcript_for(rec)
        except ValueError as e:
            problems.append(str(e))
            continue
        transcript_path = os.path.join(transcript_dir, f"{rec['id']}.txt")
        if os.path.isfile(transcript_path):
            existing = read_transcript(transcript_path)
            same_words = [w for line in existing.hindi for w in tokenize(line)] == [w for line in hindi for w in tokenize(line)]
            if same_words and [segment_line(s) for s in existing.segments] == [segment_line(s) for s in segments]:
                kept += 1                                 # already there (maybe punctuated / translated since): keep the text
                audio_path = os.path.join(audio_dir, f"{rec['id']}.wav")
                if not os.path.isfile(audio_path):        # rebuilding from archived transcripts: the audio still comes in
                    build.copy_audio(rec["audio"], audio_path)
                    written += 1
                continue
            if not args.overwrite:
                problems.append(f"{rec['id']}: {transcript_path} exists with different words or segments (--overwrite)")
                continue
        audio_path = os.path.join(audio_dir, f"{rec['id']}.wav")
        build.copy_audio(rec["audio"], audio_path)
        write_transcript(transcript_path, hindi, header=header, segments=segments)
        written += 1
    print(json.dumps({"written": written, "already_there": kept, "per_category": per_category,
                      "problems": len(problems)}, ensure_ascii=False))
    for problem in problems[:20]:
        print("  ", problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
