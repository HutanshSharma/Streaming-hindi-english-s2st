# Run the whole pipeline: (import) -> English -> preprocess -> align -> generate -> validate.
#
#     python main.py                                        # data/audio + data/transcript -> out/parta
#     python main.py --import <batch folder> <batch folder> --speaker-per-batch --english given
#     python main.py --data <data> --out <out> --english auto
#     python main.py --out out/parta --reuse-audio --ids hp-0408 hp-3027
#
# Every option of `python -m feeding_engine` is accepted (see --help); the extra
# ones are --import, --speaker-per-batch, --english and --no-validate.
#
# --english says where the English of the records comes from (feeding_engine/english.py):
#   given   every transcript must carry it (the team recordings with their scripts); a missing one stops the run
#   auto    (default) a transcript without ENGLISH gets it from the pipeline before alignment: punctuation when the
#           Hindi is still unsplit, the translation archive when it has these lines, Sarvam-Translate otherwise
#   skip    align everything; a clip without ENGLISH is held back as missing_translation
# Exit code 0 only when every clip was processed and every kept record validates.
import argparse
import os
import sys

from feeding_engine import engine
from feeding_engine.english import MODES, ensure_english
from feeding_engine.import_batches import import_batch
from feeding_engine.ingest import discover
from generator.validate import validate_manifest


def main(argv=None):
    extra = argparse.ArgumentParser(add_help=False)
    extra.add_argument("--import", dest="batches", nargs="+", default=[],
                       help="recording-batch folders or .zip files to import into <data> first")
    extra.add_argument("--speaker-per-batch", action="store_true",
                       help="with --import: one speaker id per batch (only if one person recorded each batch)")
    extra.add_argument("--english", choices=MODES, default="auto",
                       help="given: every transcript must have ENGLISH; auto: write it where missing (default); "
                            "skip: hold such clips back as missing_translation")
    extra.add_argument("--no-validate", action="store_true", help="skip the final validation pass")
    known, rest = extra.parse_known_args(argv)
    if "-h" in rest or "--help" in rest:
        print("python main.py [--import <batch folders or zips>] [--speaker-per-batch] [--english given|auto|skip] "
              "[--no-validate] [every option of python -m feeding_engine]")
        extra.print_help()
    settings = engine.parse_args(rest)
    sys.stdout.reconfigure(encoding="utf-8")

    print("== 1/4 import")
    for source in known.batches:
        print(f"{source}: {import_batch(source, settings.data, known.speaker_per_batch)}")
    if not known.batches:
        print(f"nothing to import; using {settings.data}/audio and {settings.data}/transcript")

    print(f"== 2/4 English ({known.english})")
    clips, _ = discover(settings.data, settings.ids)
    clips = clips[: settings.limit] if settings.limit else clips
    ensure_english(settings.data, known.english, [clip.clip_id for clip in clips], settings.device)

    print("== 3/4 preprocess, align, generate")
    status = engine.run(settings)

    if not known.no_validate:
        print("== 4/4 validate")
        manifest = os.path.join(settings.out, "manifest.jsonl")
        result = validate_manifest(manifest) if os.path.isfile(manifest) else {"records": 0, "failing": 0, "problems": {}}
        print(f"{result['records']} records, {result['failing']} failing")
        for clip_id, problems in list(result["problems"].items())[:20]:
            print(f"  {clip_id}: " + "; ".join(problems))
        status = status or (1 if result["failing"] else 0)
    sys.exit(status)


if __name__ == "__main__":
    main()
