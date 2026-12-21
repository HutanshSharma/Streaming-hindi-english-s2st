# Turn recording batches into the pipeline's input layout.
#
# A recording batch is a folder (or a zip of one) holding one script file with
# many scripts and a recording/ folder:
#
#     batch_12/batch_012.txt              60 scripts, each:
#         hp-0408   |   A wardrobe ordered and still not delivered   |   about 44 seconds
#         HINDI     ... one sentence per line
#         HINGLISH  ... the same sentences, romanised
#         ENGLISH   ... the reference translation
#     batch_12/recording/hp-0408.mp4      one recording per script
#
# A script whose HINGLISH line count differs from its HINDI is imported without the HINGLISH
# (and reported); HINDI and ENGLISH must line up, or the batch is refused.
#
# Output:
#
#     data/audio/hp-0408.mp4              the recording, copied unchanged
#     data/transcript/hp-0408.txt         title + HINDI / HINGLISH / ENGLISH sections
#     data/batch_mapping.csv              which recording became which script id, and how
#
#     python -m feeding_engine.import_batches <batch folders> --match-by-content --speaker-per-batch
#     python -m feeding_engine.import_batches <batch folders> --data <data> --speaker-per-batch --no-english --batch-ids
#
# With --no-english the scripts' ENGLISH stays out of the transcripts and the pipeline's own translator
# writes the English (prepare_text --skip-punctuation): the Hindi text and the audio are then the only inputs.
#
# With --batch-ids the clip id carries the batch, batch_23_hp_1324 instead of hp-1324, so the same script id
# used by two batches (the script files' numbering clashed in the second drop) never collides. Without it the
# clip id is the script id, and a second batch with the same id and a different script is refused.
#
# Which recording reads which script is decided in two ways:
#
# - By name, when the file name carries the script id. Names are read loosely, because
#   recordings arrive renamed by phones and chat apps: hp-1153.m4a.mp4, hp_1626.wav and
#   hp-2863_copy.m4a are all taken as their id.
# - By content (--match-by-content), for files named "WhatsApp Audio 2026-..." or
#   "Recording (58)". Each is transcribed with the fast Hindi model and matched to the
#   script of its batch that it reads. The 60 scripts of a batch are on 60 different
#   subjects, so the right one stands far above the rest. A match is accepted only if it is
#   both good enough and clearly better than the runner-up; what is left (a second take of a
#   script, a recording of something else) is listed as unmapped, never guessed.
#
# Either way the pairing is only a proposal: the pipeline's transcript check compares every
# recording with its script again, with a better ASR, before a clip enters the dataset.
#
# batch_mapping.csv is the record of these decisions. A file already listed there is mapped
# as the list says, without transcribing again, so a rebuild is repeatable; edit a row by
# hand (how = manual) to correct a pairing.
import argparse
import csv
import glob
import os
import re
import shutil
import sys
import tempfile
import zipfile

from preprocessor.numbers import spell_out
from preprocessor.text import fold
from preprocessor.transcript import write_transcript

HEADER_RE = re.compile(r"^(hp-\d{4})\s+\|\s+(.*?)\s+\|\s+about (\d+) seconds\s*$")
SECTIONS = {"HINDI": "hindi", "HINGLISH": "hinglish"}
ID_IN_NAME_RE = re.compile(r"hp[-_ ]?(\d{4})", re.IGNORECASE)
# Extensions the pipeline does not list, renamed to the usual one for the same content.
AUDIO_EXTENSION_FOR = {".mpeg": ".mp3", ".mpga": ".mp3"}
MIN_SCORE, MIN_MARGIN = 0.45, 0.15        # a content match must score this much, and beat the runner-up by this much
MAPPING_COLUMNS = ["batch", "file", "id", "how", "score", "runner_up", "note"]


# All scripts of a batch file: [{id, title, hindi, hinglish, english}].
def parse_script_file(text):
    scripts, current, section = [], None, None
    for raw in text.splitlines():
        line = raw.strip()
        header = HEADER_RE.match(raw.rstrip())
        if header:
            current = {"id": header.group(1), "title": header.group(2), "hindi": [], "hinglish": [], "english": []}
            scripts.append(current)
            section = None
        elif current is None or not line or line.startswith(("-----", "=====", "***")):
            continue
        elif line in SECTIONS:
            section = SECTIONS[line]
        elif line.startswith("ENGLISH"):
            section = "english"
        elif section:
            current[section].append(line)
    for s in scripts:
        if not len(s["hindi"]) == len(s["english"]) > 0:
            raise ValueError(f"{s['id']}: HINDI/ENGLISH line counts differ ({len(s['hindi'])}/{len(s['english'])})")
        if len(s["hinglish"]) != len(s["hindi"]):
            # The HINGLISH is a reading aid for the speaker and never enters a record. A script whose
            # HINGLISH does not line up with its HINDI (a line split or left over while the script was
            # edited) is imported without it and reported; the transcript check then decides whether the
            # speaker read the HINDI as written.
            print(f"{s['id']}: HINGLISH has {len(s['hinglish'])} lines against {len(s['hindi'])} HINDI lines; "
                  "imported without HINGLISH", flush=True)
            s["hinglish"] = []
    return scripts


# --- which recording reads which script -----------------------------------------------

# The script id a file name carries ("hp_1626.wav", "hp-2863_copy.m4a" -> "hp-1626", "hp-2863"), or None.
def name_id(file_name):
    found = ID_IN_NAME_RE.search(file_name)
    return f"hp-{found.group(1)}" if found else None


# A script as the speaker reads it, folded for comparison with ASR text.
def script_text(script):
    return fold(" ".join(spell_out(line)[0] for line in script["hindi"]))


# Pair transcribed recordings with scripts.
#
# heard: {file: ASR text}; scripts: {id: script text}. Similarity is the cosine of
# character 2-4-gram TF-IDF vectors (spelling variants and ASR slips change few n-grams).
# Each script goes to at most one recording (best total similarity). Returns
# {file: {"id" or None, "score", "runner_up", "best"}}; id is None when the best script
# is too weak, not clearly ahead of the second-best, or already taken by a better take.
def match_texts(heard, scripts, min_score=MIN_SCORE, min_margin=MIN_MARGIN):
    from scipy.optimize import linear_sum_assignment
    from sklearn.feature_extraction.text import TfidfVectorizer

    files, ids = sorted(heard), sorted(scripts)
    if not files or not ids:
        return {f: {"id": None, "score": 0.0, "runner_up": 0.0, "best": None} for f in files}
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), sublinear_tf=True)
    script_vectors = vectorizer.fit_transform([scripts[i] for i in ids])
    similarity = (vectorizer.transform([fold(heard[f]) for f in files]) @ script_vectors.T).toarray()
    rows, columns = linear_sum_assignment(-similarity)
    assigned = dict(zip(rows.tolist(), columns.tolist()))
    result = {}
    for r, file in enumerate(files):
        order = similarity[r].argsort()[::-1]
        best, score = int(order[0]), float(similarity[r, order[0]])
        runner_up = float(similarity[r, order[1]]) if len(ids) > 1 else 0.0
        accepted = assigned.get(r) == best and score >= min_score and score - runner_up >= min_margin
        result[file] = {"id": ids[best] if accepted else None, "score": round(score, 3),
                        "runner_up": round(runner_up, 3), "best": ids[best]}
    return result


# The fast Hindi ASR, loaded on first use: the text of a recording, for content matching.
class Listener:
    def __init__(self, device="cuda"):
        self.device, self.model = device, None

    def text(self, path):
        from preprocessor.audio import decode, resample
        if self.model is None:
            from wordalignment.hindi_wav2vec2 import HindiWav2Vec2Aligner
            self.model = HindiWav2Vec2Aligner(self.device)
        samples, rate = decode(path)
        return self.model.greedy_text(self.model.emission(resample(samples.mean(axis=1), rate, 16000)))


# {(batch, file): row} from batch_mapping.csv.
def read_mapping(path):
    if not os.path.isfile(path):
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {(row["batch"], row["file"]): row for row in csv.DictReader(f)}


def write_mapping(path, mapping):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=MAPPING_COLUMNS)
        writer.writeheader()
        writer.writerows(sorted(mapping.values(), key=lambda row: (row["batch"], row["file"])))


def _row(batch, file, clip_id, how, score="", runner_up="", note=""):
    return {"batch": batch, "file": file, "id": clip_id or "", "how": how, "score": score, "runner_up": runner_up, "note": note}


# --- reading a batch --------------------------------------------------------------------

# Read access to a batch folder.
class _Folder:
    def __init__(self, path):
        self.path, self.name = path, os.path.basename(os.path.normpath(path))

    def script_text(self):
        found = [n for n in os.listdir(self.path) if n.lower().endswith(".txt")]
        if len(found) != 1:
            raise SystemExit(f"{self.path}: expected one script .txt, found {found}")
        return open(os.path.join(self.path, found[0]), encoding="utf-8-sig").read()

    # {file name: handle} of the recording/ folder.
    def recordings(self):
        folder = os.path.join(self.path, "recording")
        return {n: n for n in sorted(os.listdir(folder))} if os.path.isdir(folder) else {}

    def copy_recording(self, name, destination):
        shutil.copyfile(os.path.join(self.path, "recording", name), destination)

    # (path to decode, whether the caller must delete it).
    def local_path(self, name):
        return os.path.join(self.path, "recording", name), False


# Read access to a zipped batch folder. Member names are never used as output
# paths, so a malicious archive cannot write outside data/.
class _Zip:
    def __init__(self, path):
        self.zip = zipfile.ZipFile(path)
        members = [m for m in self.zip.namelist() if not m.endswith("/")]
        tops = {m.split("/", 1)[0] for m in members}
        self.name = tops.pop() if len(tops) == 1 else os.path.splitext(os.path.basename(path))[0]
        self.members = members

    def script_text(self):
        found = [m for m in self.members if m.lower().endswith(".txt") and "/recording/" not in m]
        if len(found) != 1:
            raise SystemExit(f"{self.zip.filename}: expected one script .txt, found {found}")
        return self.zip.read(found[0]).decode("utf-8-sig")

    def recordings(self):
        return {os.path.basename(m): m for m in sorted(self.members) if "/recording/" in m}

    def copy_recording(self, member, destination):
        with self.zip.open(member) as src, open(destination, "wb") as dst:
            shutil.copyfileobj(src, dst)

    def local_path(self, member):
        handle, path = tempfile.mkstemp(suffix=os.path.splitext(member)[1])
        os.close(handle)
        self.copy_recording(member, path)
        return path, True


# Decide which script each recording of a batch reads. Adds one row per recording to
# `mapping` and returns {script id: recording handle}.
def map_recordings(batch, scripts, mapping, listener=None):
    recordings, ids = batch.recordings(), {s["id"] for s in scripts}
    chosen, undecided = {}, []
    for name, handle in recordings.items():
        row = mapping.get((batch.name, name))
        if row and row["how"] in ("name", "content", "manual") and row["id"] in ids and row["id"] not in chosen:
            chosen[row["id"]] = handle                                   # decided before: keep it
            continue
        if row and row["how"] == "none" and listener is None:
            continue                                                     # known to be unmapped; nothing new to try
        clip_id = name_id(name)
        if clip_id in ids and clip_id not in chosen:
            chosen[clip_id] = handle
            mapping[batch.name, name] = _row(batch.name, name, clip_id, "name")
        else:
            note = (f"name says {clip_id}, which is not in this batch's script" if clip_id and clip_id not in ids
                    else f"second file named {clip_id}" if clip_id else "")
            undecided.append((name, handle, note))

    if undecided and listener is None:
        for name, _, note in undecided:
            mapping[batch.name, name] = _row(batch.name, name, "", "none", note=note or "no script id in the file name")
    elif undecided:
        heard = {}
        for name, handle, _ in undecided:
            path, temporary = batch.local_path(handle)
            try:
                heard[name] = listener.text(path)
            except Exception as e:                                       # an unreadable file stays unmapped
                heard[name] = ""
                print(f"{batch.name}: could not transcribe {name}: {type(e).__name__}: {e}")
            finally:
                if temporary:
                    os.remove(path)
        matches = match_texts(heard, {s["id"]: script_text(s) for s in scripts if s["id"] not in chosen})
        for name, handle, note in undecided:
            m = matches[name]
            if m["id"]:
                chosen[m["id"]] = handle
                mapping[batch.name, name] = _row(batch.name, name, m["id"], "content", m["score"], m["runner_up"], note)
            else:
                why = ("nothing could be transcribed" if not heard[name].strip() else
                       f"closest script is {m['best']}: too weak, too close to another script, or a better take has it")
                mapping[batch.name, name] = _row(batch.name, name, "", "none", m["score"], m["runner_up"],
                                                 f"{note}; {why}" if note else why)
    return chosen


# Returns counts {imported, unchanged, no_recording, by_name, by_content, unmapped_recordings}.
def import_batch(source, data_dir, speaker_per_batch=False, overwrite=False, mapping=None, listener=None,
                 with_english=True, batch_ids=False):
    if not os.path.exists(source):
        raise SystemExit(f"{source}: no such folder or zip file")
    batch = _Zip(source) if source.lower().endswith(".zip") else _Folder(source)
    audio_dir, transcript_dir = os.path.join(data_dir, "audio"), os.path.join(data_dir, "transcript")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(transcript_dir, exist_ok=True)
    mapping = {} if mapping is None else mapping
    scripts = parse_script_file(batch.script_text())
    chosen = map_recordings(batch, scripts, mapping, listener)
    rows = [row for (name, _), row in mapping.items() if name == batch.name]
    counts = {"imported": 0, "unchanged": 0, "no_recording": 0,
              "by_name": sum(r["how"] == "name" for r in rows), "by_content": sum(r["how"] == "content" for r in rows),
              "unmapped_recordings": sum(r["how"] == "none" for r in rows)}
    for script in scripts:
        recording = chosen.get(script["id"])
        if recording is None:
            counts["no_recording"] += 1
            continue
        # --batch-ids: batch_23_hp_1324; otherwise the script id itself
        clip_id = f"{batch.name}_{script['id'].replace('-', '_')}" if batch_ids else script["id"]
        extension = os.path.splitext(recording)[1].lower()
        audio_path = os.path.join(audio_dir, clip_id + AUDIO_EXTENSION_FOR.get(extension, extension))
        transcript_path = os.path.join(transcript_dir, clip_id + ".txt")
        header = {"title": script["title"], "origin": batch.name,
                  "speaker": f"spk-{batch.name}" if speaker_per_batch else None}

        existing_audio = glob.glob(os.path.join(glob.escape(audio_dir), clip_id + ".*"))
        temporary = transcript_path + ".new"
        write_transcript(temporary, script["hindi"], script["english"] if with_english else None,
                         script["hinglish"], header)
        if (existing_audio or os.path.exists(transcript_path)) and not overwrite:
            same_text = os.path.exists(transcript_path) and open(temporary, "rb").read() == open(transcript_path, "rb").read()
            os.remove(temporary)
            if not same_text or [os.path.normpath(p) for p in existing_audio] != [os.path.normpath(audio_path)]:
                raise SystemExit(f"{clip_id} already exists in {data_dir} with different content; use --overwrite to "
                                 f"replace it, or --batch-ids if two batches use the same script id")
            counts["unchanged"] += 1
            continue
        for old in existing_audio:
            os.remove(old)
        os.replace(temporary, transcript_path)
        batch.copy_recording(recording, audio_path)
        counts["imported"] += 1
    return counts


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.import_batches",
                                description="Turn recording batches (folders or zips) into the pipeline's input layout.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("batches", nargs="+", help="batch folders and/or .zip files")
    p.add_argument("--data", default="data", help="writes <data>/audio, <data>/transcript and <data>/batch_mapping.csv")
    p.add_argument("--speaker-per-batch", action="store_true",
                   help="write 'speaker: spk-<batch>' (only if one person recorded each whole batch)")
    p.add_argument("--match-by-content", action="store_true",
                   help="transcribe recordings whose name has no script id and match them to the batch's scripts")
    p.add_argument("--device", default="cuda", help="for --match-by-content")
    p.add_argument("--overwrite", action="store_true", help="replace clips that already exist with different content")
    p.add_argument("--no-english", action="store_true",
                   help="leave the scripts' ENGLISH out of the transcripts; prepare_text --skip-punctuation then "
                        "writes the English with the pipeline's translator")
    p.add_argument("--batch-ids", action="store_true",
                   help="clip ids carry the batch (batch_23_hp_1324 instead of hp-1324), so the same script id in two "
                        "batches never collides")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    mapping_path = os.path.join(args.data, "batch_mapping.csv")
    mapping = read_mapping(mapping_path)
    listener = Listener(args.device) if args.match_by_content else None
    total = {}
    try:
        for source in args.batches:
            counts = import_batch(source, args.data, args.speaker_per_batch, args.overwrite, mapping, listener,
                                  with_english=not args.no_english, batch_ids=args.batch_ids)
            print(source, counts, flush=True)
            for key, value in counts.items():
                total[key] = total.get(key, 0) + value
    finally:
        write_mapping(mapping_path, mapping)
    print("TOTAL", total)
    print(f"mapping written to {mapping_path}")


if __name__ == "__main__":
    main()
