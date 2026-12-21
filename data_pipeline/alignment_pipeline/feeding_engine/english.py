# The English of every transcript before alignment: given with the transcript, or written by the pipeline.
#
#     python -m feeding_engine.english --data <data>              # report: which clips have English, which do not
#     python -m feeding_engine.english --data <data> --mode auto  # complete the ones without
#
# main.py runs this between import and alignment, with --english <mode>:
#
#   given   every transcript with speech must already carry an ENGLISH section (team recordings with their
#           scripts). A clip without one stops the run before any model is loaded, listing the clips.
#   auto    (default) a transcript with ENGLISH is used as it is; one without gets it from the pipeline, in
#           this order: punctuation when the Hindi is still unsplit words (Cadence), then the translation
#           archive when it holds a translation of exactly these Hindi lines (no model), then Sarvam-Translate
#           for what is still missing. Every step writes into the transcript file, so the next run finds the
#           English there and no model runs twice.
#   skip    the pipeline aligns everything and holds a clip without ENGLISH back as missing_translation, to be
#           filled in later with feeding_engine.attach_english (the way the 100 h build was made in steps).
#
# The record says which case applied: translation_method starts with "human" for English given with the
# transcript and with "machine" for English the pipeline wrote.
import argparse
import glob
import json
import os
import sys

from preprocessor.transcript import read_transcript

MODES = ("auto", "given", "skip")


# No model is imported until auto needs one, so the report and the given check run without a GPU environment.
def _transcripts(data, ids):
    wanted = set(ids) if ids else None
    return [p for p in sorted(glob.glob(os.path.join(data, "transcript", "*.txt")))
            if wanted is None or os.path.splitext(os.path.basename(p))[0] in wanted]


# Clip ids by state: given (ENGLISH present), missing (speech but no ENGLISH), no_speech.
def status(data, ids=None):
    out = {"given": [], "missing": [], "no_speech": []}
    for path in _transcripts(data, ids):
        t = read_transcript(path)
        out["no_speech" if not t.has_speech else "given" if t.english else "missing"].append(t.clip_id)
    return out


def _show(state):
    return ", ".join(f"{k} {len(v)}" for k, v in state.items())


# Returns the ids still without English after the step (empty for given and for a completed auto).
def ensure_english(data, mode, ids=None, device="cuda", max_words=40, group=64, batch_size=8, bits=4):
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}")
    state = status(data, ids)
    print(f"English ({mode}): {_show(state)}")
    missing = state["missing"]
    if mode == "skip" or not missing:
        if missing:
            print(f"  {len(missing)} clips will be held back as missing_translation")
        return missing
    if mode == "given":
        shown = ", ".join(missing[:20]) + (" ..." if len(missing) > 20 else "")
        raise SystemExit(f"--english given, but {len(missing)} transcripts with speech have no ENGLISH section: {shown}")

    from feeding_engine.prepare_text import punctuate, translate_clips
    from feeding_engine.use_archived_english import use_archived
    paths = _transcripts(data, missing)
    punctuate(paths, device, max_words, redo=False)          # only Hindi-only transcripts not yet punctuated
    archive = os.path.join(data, "translation_archive.jsonl")
    if os.path.isfile(archive):
        result = use_archived(data, model="", ids=missing)   # any archived translation of exactly these lines
        print("  archive: " + json.dumps(result["outcomes"], ensure_ascii=False))
    missing = status(data, missing)["missing"]
    if missing:
        import torch
        torch.cuda.empty_cache()
        translate_clips(_transcripts(data, missing), device, group, os.path.join(data, "prepare_text_report.jsonl"),
                        archive, batch_size, bits)
        torch.cuda.empty_cache()
        missing = status(data, missing)["missing"]
    print(f"English after the step: {_show(status(data, ids))}")
    return missing


def main(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine.english",
                                description="Report or complete the English of the transcripts before alignment.")
    p.add_argument("--data", default="data", help="folder holding transcript/")
    p.add_argument("--ids", nargs="*", help="only these clip ids")
    p.add_argument("--mode", choices=MODES, help="given, auto or skip (see the module header); default: report only")
    p.add_argument("--device", default="cuda")
    args = p.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.mode is None:
        state = status(args.data, args.ids)
        print(json.dumps({k: {"count": len(v), "ids": v[:20]} for k, v in state.items()}, ensure_ascii=False, indent=1))
        return
    ensure_english(args.data, args.mode, args.ids, args.device)


if __name__ == "__main__":
    main()
