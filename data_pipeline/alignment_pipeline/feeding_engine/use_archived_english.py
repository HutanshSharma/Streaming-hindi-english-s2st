# Choose which machine translation the transcripts carry, from the translation archive.
#
#     python -m feeding_engine.use_archived_english --data <data> --model sarvam-translate --clear-others
#     python -m feeding_engine.prepare_text --data <data> --skip-punctuation     # translates what was cleared
#
# Every English a step ever wrote is kept in <data>/translation_archive.jsonl, one row per clip and run:
# Sarvam-Translate's own output (how "clip" or "sentence") and English imported from outside (how
# "imported"). This step writes one of them back into the transcripts, so the dataset can be switched
# from one translation to another, and back, without running a model:
#
# - For each transcript with speech, the latest archive row whose model contains --model and whose
#   Hindi lines are exactly the transcript's HINDI lines is written as its ENGLISH section, with the
#   translation_method line the step that made it writes.
# - A clip with no such row is left as it is, or with --clear-others its ENGLISH section and its
#   translation headers are removed, so that `prepare_text` translates it next.
# - A human translation (translation_method starting with "human") is never touched.
# - translation_issues is not copied: run `prepare_text --recheck` afterwards, so the current checks decide.
#
# Nothing is lost: the English it replaces is already in the archive (every writer archives what it writes).
import argparse
import collections
import json
import os
import sys

from feeding_engine.prepare_text import _transcripts
from preprocessor.transcript import read_transcript, write_transcript

TRANSLATION_KEYS = ("translation_method", "translation_issues", "translation_unclear")
SARVAM_METHOD = {"clip": "machine: {model}, whole clip with numbered lines, digit strings protected; not reviewed",
                 "sentence": "machine: {model}, sentence by sentence, digit strings protected; not reviewed"}


# {clip id: the last archive row whose model contains `model`} (the archive is append-only).
def latest_rows(archive_path, model):
    rows = {}
    with open(archive_path, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            if model.lower() in str(row.get("model", "")).lower():
                rows[row["id"]] = row
    return rows


GUARDED_METHOD = {"clip": "machine: {model}, whole clip with numbered lines, letter codes, digit strings and amounts protected (rev 3), "
                          "lines failing a check retried with beam search; not reviewed",
                  "sentence": "machine: {model}, sentence by sentence, letter codes, digit strings and amounts protected (rev 3), "
                              "lines failing a check retried with beam search; not reviewed"}


def method_of(row):
    if row["how"] in SARVAM_METHOD:
        table = GUARDED_METHOD if "model_input" in row else SARVAM_METHOD      # rows of the improved translator
        return table[row["how"]].format(model=row["model"])
    return row["model"]                                   # imported rows store the method line they were written with


def use_archived(data, model, clear_others=False, ids=None):
    rows = latest_rows(os.path.join(data, "translation_archive.jsonl"), model)
    outcomes = collections.Counter()
    for path in _transcripts(data, ids):
        t = read_transcript(path)
        if not t.has_speech:
            outcomes["no speech, nothing to do"] += 1
            continue
        if t.header.get("translation_method", "").startswith("human"):
            outcomes["human translation, left alone"] += 1
            continue
        header = {k: v for k, v in t.header.items() if k not in TRANSLATION_KEYS}
        row = rows.get(t.clip_id)
        if row is not None and row["hindi"] == list(t.hindi):
            header["translation_method"] = method_of(row)
            if row.get("unclear"):
                header["translation_unclear"] = ", ".join(row["unclear"])
            same = list(t.english) == row["english"] and t.header.get("translation_method") == header["translation_method"]
            write_transcript(path, list(t.hindi), english=list(row["english"]), hinglish=list(t.hinglish),
                             header=header, segments=t.segments)
            outcomes["already this English" if same else "English taken from the archive"] += 1
            continue
        if row is not None:
            outcomes["archive row found but its Hindi differs, not used"] += 1
        if clear_others and t.english:
            write_transcript(path, list(t.hindi), english=None, hinglish=list(t.hinglish), header=header,
                             segments=t.segments)
            outcomes["no English from this model: cleared, to be translated"] += 1
        else:
            outcomes["no English from this model: left as it is"] += 1
    return {"model": model, "archive_rows_from_model": len(rows), "outcomes": dict(outcomes)}


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.use_archived_english",
                                description="Choose which machine translation the transcripts carry, from the translation archive.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--data", default="data", help="folder holding transcript/ and translation_archive.jsonl")
    p.add_argument("--model", required=True, help='part of the archived model name, e.g. "sarvam-translate"')
    p.add_argument("--clear-others", action="store_true",
                   help="remove the English of clips this model never translated, so prepare_text translates them")
    p.add_argument("--ids", nargs="*", help="only these clip ids")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(use_archived(args.data, args.model, args.clear_others, args.ids), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
