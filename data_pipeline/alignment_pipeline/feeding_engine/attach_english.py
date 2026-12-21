# Put the English of the transcripts into a finished run, without aligning again.
#
#     python -m feeding_engine.attach_english --data <data> --run <out>
#
# A run on transcripts without English holds every clip back as missing_translation, but its
# word and sentence times are final: they depend on the audio and the Hindi words only. Once
# feeding_engine.prepare_text has written the ENGLISH lines, this step copies them into the
# records and decides again which records go into the manifest. No model runs; it takes minutes.
#
# Per clip:
# - The Hindi sentences of the transcript must still be exactly the hi_text sentences of the
#   record. If they are not (the transcript was edited or punctuated again), the record is left
#   as it was and counted: that clip has to go through the pipeline again.
# - en_text and translation_method are filled in from the transcript.
# - missing_translation is dropped, translation_issues and translation_unclear are set from the
#   transcript header, the record is validated again, and excluded_for is decided again with the
#   exclude list of the run plus translation_issues: the run never saw this English, so a clip
#   whose translation failed a check is held back for review. translation_unclear (the translator
#   was unsure of a word) is a note in the QA and review.csv only; the clip goes into the manifest.
# - Everything else in the QA (transcript check, word flags, review items) stays as measured.
#
# The files of the run are replaced only at the end. The run as it was before is kept in
# <run>/before_english/ (the first time only), so the measured times cannot be lost. The step
# can be repeated, for example after a reviewer has corrected ENGLISH lines.
import argparse
import collections
import json
import os
import shutil
import sys
import time

from generator.validate import validate_record
from generator.writers import RunOutputs, _rows
from preprocessor.text import has_figures
from preprocessor.transcript import hindi_sentences, read_transcript

HUMAN_METHOD = "human: reference translation written with the script"
TRANSLATION_FLAGS = ("translation_issues", "translation_unclear")
RUN_FILES = ("manifest.jsonl", "excluded.jsonl", "qa.jsonl", "review.csv", "run_stats.json")


# Fill the English of one clip into its record and QA row. Returns what happened, as a short string.
def update(record, qa, transcript, run, exclude):
    if not transcript.has_speech:
        return "no speech, nothing to attach"
    if not transcript.english:
        return "transcript has no English yet"
    try:
        sentences, _ = hindi_sentences(transcript)
    except ValueError:
        return "transcript cannot be read"
    # A line with figures was spelled out from the audio during the run, so only lines without
    # figures can be compared letter for letter.
    same = len(sentences) == len(record["sentences"]) and all(
        has_figures(line) or text == stored["hi_text"]
        for line, text, stored in zip(transcript.hindi, sentences, record["sentences"]))
    if not same:
        return "transcript changed since the run, needs the pipeline again"
    for stored, english in zip(record["sentences"], transcript.english):
        stored["en_text"] = english.strip()
    record["translation_method"] = transcript.header.get("translation_method") or HUMAN_METHOD
    flags = [f for f in qa["flags"] if f not in ("missing_translation",) + TRANSLATION_FLAGS]
    for key in TRANSLATION_FLAGS:
        if transcript.header.get(key):
            flags.append(key)
    qa["flags"] = flags
    qa["header"] = transcript.header
    qa["validation_problems"] = validate_record(record, run)
    qa["excluded_for"] = sorted(exclude & set(flags)) + (["validation"] if qa["validation_problems"] else [])
    return "English attached"


def attach(data, run):
    with open(os.path.join(run, "run_stats.json"), encoding="utf-8") as f:
        stats = json.load(f)
    exclude = set(stats["settings"]["exclude_flags"]) | {"translation_issues"}
    stats["settings"]["exclude_flags"] = sorted(exclude)
    records = {row["id"]: row for row in _rows(os.path.join(run, "manifest.jsonl"))}
    records.update({row["record"]["id"]: row["record"] for row in _rows(os.path.join(run, "excluded.jsonl"))})

    work = os.path.join(run, "attach_work")
    shutil.rmtree(work, ignore_errors=True)
    outputs, outcomes, started = RunOutputs(work), collections.Counter(), time.time()
    for n, qa in enumerate(_rows(os.path.join(run, "qa.jsonl")), 1):
        record = records.pop(qa["id"], None)
        if record is None:
            outcomes["QA row without a record, dropped"] += 1
            continue
        path = os.path.join(data, "transcript", qa["id"] + ".txt")
        outcomes[update(record, qa, read_transcript(path), run, exclude) if os.path.isfile(path)
                 else "transcript file missing"] += 1
        outputs.add(record, qa)
        if n % 2000 == 0:
            print(f"  {n} clips, {time.time() - started:.0f} s", flush=True)
    outputs.close()

    backup = os.path.join(run, "before_english")
    if not os.path.isdir(backup):                         # keep the run exactly as the aligners left it
        os.makedirs(backup)
        for name in RUN_FILES:
            if os.path.isfile(os.path.join(run, name)):
                shutil.copy2(os.path.join(run, name), os.path.join(backup, name))
    stats.update({"records": outputs.kept, "excluded": outputs.excluded, "hours": round(outputs.hours, 3),
                  "flag_counts": outputs.flag_counts,
                  "english_attached": {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "data": data, "outcomes": dict(outcomes)}})
    for name in RUN_FILES[:4]:
        os.replace(os.path.join(work, name), os.path.join(run, name))
    with open(os.path.join(run, "run_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    os.rmdir(work)

    held = collections.Counter(reason for row in _rows(os.path.join(run, "excluded.jsonl")) for reason in row["qa"]["excluded_for"])
    return {"outcomes": dict(outcomes), "manifest_records": outputs.kept, "manifest_hours": round(outputs.hours, 2),
            "held_back": outputs.excluded, "held_back_for": dict(held)}


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.attach_english",
                                description="Put the English of the transcripts into a finished run, without aligning again.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", default="data", help="folder holding transcript/ (with the ENGLISH lines)")
    p.add_argument("--run", default="out/parta", help="the finished run folder to update")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(attach(args.data, args.run), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
