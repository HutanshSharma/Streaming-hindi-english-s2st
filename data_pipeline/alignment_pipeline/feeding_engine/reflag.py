# Decide the transcript check of a finished run again with another threshold, without re-running the models.
#
#     python -m feeding_engine.reflag --run <out> --min-asr-similarity 0.80
#
# Every clip's similarity to what the checker ASR heard is stored in qa.jsonl
# (transcript_check.hindi_sim, with chars_per_s), so the threshold can be changed afterwards:
# asr_mismatch and asr_failed are decided again from the stored numbers with the same rule the
# pipeline uses (generator.qa.transcript_flag), word_too_long is decided again from the word times
# of the record (a word interval over --max-word-s, 2 s by default: a note for a listen, which holds
# the clip back only if the exclude list names it), excluded_for is decided again with the exclude list
# of the run (or the one given with --exclude-flags, which the run's settings then record), and manifest /
# excluded / qa / review.csv / run_stats are rewritten. Everything
# else in the records and the QA stays as measured. The run's settings record the new thresholds,
# and run_stats keeps the counts before the change. Running it again with the earlier thresholds
# restores the earlier decision.
#
# A run made before 2026-11-09 has word_too_long in its own exclude list (it held clips back then);
# --exclude-flags default applies the pipeline's current list, where it is a note.
import argparse
import collections
import json
import os
import shutil
import sys
import time

from feeding_engine.attach_english import RUN_FILES
from generator.qa import DEFAULT_EXCLUDE, MAX_WORD_S, MIN_SIMILARITY, TRANSCRIPT_RULE, transcript_flag
from generator.writers import RunOutputs, _rows

TRANSCRIPT_FLAGS = ("asr_failed", "asr_mismatch")


def reflag(run, min_similarity, min_density=None, max_word_s=MAX_WORD_S, exclude_flags=None):
    with open(os.path.join(run, "run_stats.json"), encoding="utf-8") as f:
        stats = json.load(f)
    settings = stats["settings"]
    exclude = set(settings["exclude_flags"] if exclude_flags is None else exclude_flags)
    if min_density is None:
        min_density = settings.get("min_asr_density", TRANSCRIPT_RULE["min_density"])
    rule = {"min_hindi_sim": min_similarity, "min_density": min_density}
    before = {"min_asr_similarity": settings.get("min_asr_similarity") or MIN_SIMILARITY[settings["asr_check"]],
              "min_asr_density": settings.get("min_asr_density"), "exclude_flags": sorted(settings["exclude_flags"]),
              **{k: stats[k] for k in ("records", "excluded", "hours")}}

    records = {row["id"]: row for row in _rows(os.path.join(run, "manifest.jsonl"))}
    records.update({row["record"]["id"]: row["record"] for row in _rows(os.path.join(run, "excluded.jsonl"))})
    work = os.path.join(run, "reflag_work")
    shutil.rmtree(work, ignore_errors=True)
    outputs, changes, started = RunOutputs(work), collections.Counter(), time.time()
    for n, qa in enumerate(_rows(os.path.join(run, "qa.jsonl")), 1):
        record = records.pop(qa["id"], None)
        if record is None:
            changes["QA row without a record, dropped"] += 1
            continue
        check = qa.get("transcript_check") or {}
        if check.get("hindi_sim") is not None and check.get("chars_per_s") is not None:    # no-speech clips: no check
            old = next((f for f in qa["flags"] if f in TRANSCRIPT_FLAGS), None)
            new = transcript_flag(check, rule)
            flags = [f for f in qa["flags"] if f not in TRANSCRIPT_FLAGS]
            if new:
                flags.insert(0, new)                                   # the transcript flag comes first, as in a run
            qa["flags"] = flags
            check["min_hindi_sim"] = min_similarity
            changes[f"{old or 'no flag'} -> {new or 'no flag'}"] += 1
        if record.get("hi_words"):
            too_long = any(w["end"] - w["start"] > max_word_s for w in record["hi_words"])
            had = "word_too_long" in qa["flags"]
            qa["flags"] = [f for f in qa["flags"] if f != "word_too_long"] + (["word_too_long"] if too_long else [])
            if too_long != had:
                changes["word_too_long " + ("set" if too_long else "cleared")] += 1
        qa["excluded_for"] = sorted(exclude & set(qa["flags"])) + (["validation"] if qa.get("validation_problems") else [])
        outputs.add(record, qa)
        if n % 5000 == 0:
            print(f"  {n} clips, {time.time() - started:.0f} s", flush=True)
    outputs.close()

    settings["min_asr_similarity"] = min_similarity
    settings["min_asr_density"] = min_density
    settings["max_word_s"] = max_word_s
    settings["exclude_flags"] = sorted(exclude)
    stats.update({"records": outputs.kept, "excluded": outputs.excluded, "hours": round(outputs.hours, 3),
                  "flag_counts": outputs.flag_counts,
                  "reflagged": {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "min_asr_similarity": min_similarity,
                                "min_asr_density": min_density, "max_word_s": max_word_s, "before": before,
                                "changes": dict(changes)}})
    for name in RUN_FILES[:4]:
        os.replace(os.path.join(work, name), os.path.join(run, name))
    with open(os.path.join(run, "run_stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=1)
    os.rmdir(work)

    held = collections.Counter(reason for row in _rows(os.path.join(run, "excluded.jsonl")) for reason in row["qa"]["excluded_for"])
    return {"min_asr_similarity": min_similarity, "max_word_s": max_word_s, "before": before, "changes": dict(changes),
            "manifest_records": outputs.kept, "manifest_hours": round(outputs.hours, 2),
            "held_back": outputs.excluded, "held_back_for": dict(held)}


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.reflag",
                                description="Decide the transcript check of a finished run again with another threshold, without re-running the models.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", default="out/parta", help="the finished run folder to update")
    p.add_argument("--min-asr-similarity", type=float, required=True,
                   help="asr_mismatch below this character similarity to the checker ASR (a run uses 0.90)")
    p.add_argument("--min-asr-density", type=float, help="asr_failed under this many characters per second (default: as the run)")
    p.add_argument("--max-word-s", type=float, default=MAX_WORD_S, help="word_too_long above this word length in seconds")
    p.add_argument("--exclude-flags", nargs="*", default=None,
                   help="flags that hold a clip back (default: the run's own list; 'default' = the pipeline's current default list)")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    exclude = list(DEFAULT_EXCLUDE) if args.exclude_flags == ["default"] else args.exclude_flags
    print(json.dumps(reflag(args.run, args.min_asr_similarity, args.min_asr_density, args.max_word_s, exclude),
                     ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
