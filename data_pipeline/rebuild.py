# Rebuild the delivered dataset from the Hugging Face repository (sources/ + manifest) and this code, stage by stage.
#
#     python rebuild.py --dataset <delivered dataset> --work <folder> --dry-run          # print every command
#     python rebuild.py --dataset <delivered dataset> --work <folder>                    # CPU stages, from the archives
#     python rebuild.py --dataset <delivered dataset> --work <folder> --stages stitch align-indic align-team assemble compare \
#         --python-pipeline <venv with torch>/python                                      # the GPU stages too
#
# Stages, in the order they run (each one is skipped unless named with --stages; the default is the CPU set
# "stitch team-wav assemble compare"):
#
#   stitch        indic_dataset_stitching: the source chunks are taken from <dataset>/sources/ and every clip of the
#                 archived specs.jsonl is re-rendered (byte-identical; no corpora, no model)      -> <work>/stitched
#   team-wav      build_dataset/convert_recordings.py: the raw team recordings in <dataset>/sources/recordings/audio
#                 converted to the dataset WAV format (the pipeline does this itself in align-team) -> <work>/team_wav
#   align-indic   alignment_pipeline on the stitched clips with the archived transcripts (GPU)       -> <work>/pipe/out_indic
#   align-team    alignment_pipeline on the team recordings, fed from <dataset>/sources/recordings/transcripts.jsonl
#                 (GPU)                                                                            -> <work>/pipe/out_team
#   assemble      audit -> declare the manual review -> both manifests merged under the record ids ->
#                 sources into the dataset -> source text -> folders split for the Hub -> the final English
#                 review (final_english/) -> organisers' validator                                  -> <work>/merged
#                 The manifest as it was before the final English review is kept as
#                 <work>/final_english/manifest_before.jsonl, with the change log beside it.
#                 It takes the pipeline manifests from align-indic / align-team when those ran, otherwise from
#                 build_dataset/archive/ (the pipeline's outputs), which is the quarter-hour path.
#   compare       <work>/merged against <dataset>: manifest.jsonl and the three sources/*/transcripts.jsonl byte for
#                 byte, and the WAVs of a sample of records
#
# Every stage is one or more of the commands documented in README.md and the stage READMEs; this file only runs
# them in order, in the right folder, and stops at the first failure. One environment (requirements.txt in this
# folder) runs every stage; --python-stitch and --python-pipeline can name another interpreter for the stitching
# or the alignment stage, and default to the one running this script.
import argparse
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CPU_STAGES = ["stitch", "team-wav", "assemble", "compare"]
ALL_STAGES = ["stitch", "team-wav", "align-indic", "align-team", "assemble", "compare"]
AUDIT_WORDING = "reviewed and corrected manually"


class Runner:
    def __init__(self, dry_run):
        self.dry_run = dry_run

    def run(self, args, cwd):
        shown = " ".join(f'"{a}"' if " " in a else a for a in args)
        print(f"\n[{os.path.relpath(cwd, HERE) or '.'}] $ {shown}", flush=True)
        if self.dry_run:
            return
        r = subprocess.run(args, cwd=cwd)
        if r.returncode != 0:
            sys.exit(f"stopped: the command above exited with {r.returncode}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dataset", required=True, help="the delivered dataset folder (manifest.jsonl, audio/, sources/)")
    ap.add_argument("--work", required=True, help="folder for every intermediate result")
    ap.add_argument("--stages", nargs="+", choices=ALL_STAGES, default=CPU_STAGES)
    ap.add_argument("--python-stitch", default=sys.executable, help="interpreter for indic_dataset_stitching")
    ap.add_argument("--python-pipeline", default=sys.executable, help="interpreter for alignment_pipeline (torch)")
    ap.add_argument("--mode", choices=["copy", "link"], default="link", help="how merge and finalize place audio files")
    ap.add_argument("--dry-run", action="store_true", help="print the commands, run nothing")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    dataset, work = os.path.abspath(a.dataset), os.path.abspath(a.work)
    stitching, pipeline, build, audit, final_english = (os.path.join(HERE, d) for d in (
        "indic_dataset_stitching", "alignment_pipeline", "build_dataset", "audit", "final_english"))
    stitched, team_wav, pipe, merged = (os.path.join(work, d) for d in ("stitched", "team_wav", "pipe", "merged"))
    recordings = os.path.join(dataset, "sources", "recordings")
    team_text = os.path.join(recordings, "transcripts.jsonl")
    R = Runner(a.dry_run)
    if not a.dry_run:
        os.makedirs(work, exist_ok=True)

    if "stitch" in a.stages:
        print("== stitch: the delivered clips re-rendered from the dataset's sources/")
        R.run([a.python_stitch, "-X", "utf8", "fetch.py", "--from-dataset", dataset], stitching)
        R.run([a.python_stitch, "-X", "utf8", "build.py", os.path.join(stitched, "dataset"), stitched, "--from-specs"], stitching)

    if "team-wav" in a.stages:
        print("== team-wav: the raw team recordings converted to mono 16-bit 24 kHz WAV")
        R.run([a.python_pipeline, "-X", "utf8", "convert_recordings.py", "--recordings", os.path.join(recordings, "audio"),
               "--pipeline", pipeline, "--out", team_wav], build)

    if "align-indic" in a.stages:
        print("== align-indic: the alignment pipeline on the stitched clips (GPU)")
        data = os.path.join(pipe, "indic")
        R.run([a.python_pipeline, "-X", "utf8", "-m", "feeding_engine.import_stitched", stitched, "--data", data], pipeline)
        print(f"\n[alignment_pipeline] unzip archive/transcripts_100h.zip -> {data}")
        if not a.dry_run:
            with zipfile.ZipFile(os.path.join(pipeline, "archive", "transcripts_100h.zip")) as z:
                z.extractall(data)
        R.run([a.python_pipeline, "-X", "utf8", "main.py", "--data", data, "--out", os.path.join(pipe, "out_indic"), "--english", "given",
               "--min-asr-similarity", "0.80"], pipeline)

    if "align-team" in a.stages:
        print("== align-team: the alignment pipeline on the team recordings (GPU)")
        data = os.path.join(pipe, "team")
        R.run([a.python_pipeline, "-X", "utf8", "-m", "feeding_engine.import_transcripts", team_text, "--root", dataset, "--data", data], pipeline)
        R.run([a.python_pipeline, "-X", "utf8", "main.py", "--data", data, "--out", os.path.join(pipe, "out_team"), "--english", "given"], pipeline)

    if "assemble" in a.stages:
        indic_in = os.path.join(pipe, "out_indic", "manifest.jsonl")
        team_in = os.path.join(pipe, "out_team", "manifest.jsonl")
        indic_src = indic_in if os.path.isfile(indic_in) else os.path.join(build, "archive", "indic_pipeline_output.jsonl")
        team_src = team_in if os.path.isfile(team_in) else os.path.join(build, "archive", "team_pipeline_output.jsonl")
        team_audio = os.path.dirname(team_in) if os.path.isfile(team_in) else team_wav
        print(f"== assemble: from {os.path.relpath(indic_src, HERE)} and {os.path.relpath(team_src, HERE)}")
        if os.path.isdir(merged) and not a.dry_run:
            shutil.rmtree(merged)
        audited = os.path.join(work, "audit", "manifest_indic.jsonl")
        if not a.dry_run:
            os.makedirs(os.path.dirname(audited), exist_ok=True)
        R.run([sys.executable, "-X", "utf8", os.path.join(audit, "apply_audit.py"), "--manifest", indic_src, "--decisions", os.path.join(audit, "decisions.json"),
               "--dataset", "indic_and_hiacc", "--out", audited], audit)
        stamped = os.path.join(work, "audit", "manifest_indic_stamped.jsonl")
        R.run([sys.executable, "-X", "utf8", "stamp_translation_method.py", "--manifest", audited,
               "--decisions", os.path.join(audit, "decisions.json"), "--wording", AUDIT_WORDING, "--out", stamped], build)
        R.run([sys.executable, "-X", "utf8", "merge_dataset.py", "--out", merged, "--mode", a.mode,
               "--source", "indic", stamped, os.path.join(stitched, "dataset"),
               "--source", "team", team_src, team_audio], build)
        R.run([sys.executable, "-X", "utf8", "finalize_sources.py", "--dataset", merged, "--corpus", "team recordings",
               "--from", os.path.join(recordings, "audio"), "--to", "sources/recordings/audio", "--mode", a.mode], build)
        R.run([sys.executable, "-X", "utf8", "finalize_sources.py", "--dataset", merged, "--corpus", "HiACC",
               "--from", os.path.join(dataset, "sources", "hiacc", "audio"), "--to", "sources/hiacc/audio", "--flatten", "--search", "--mode", a.mode], build)
        R.run([sys.executable, "-X", "utf8", "finalize_sources.py", "--dataset", merged, "--corpus", "IndicVoices",
               "--from", os.path.join(dataset, "sources", "indicvoices", "audio"), "--to", "sources/indicvoices/audio", "--flatten", "--search", "--mode", a.mode], build)
        R.run([sys.executable, "-X", "utf8", "write_source_text.py", "--dataset", merged, "--stitched", stitched,
               "--recordings-transcripts", team_text], build)
        R.run([sys.executable, "-X", "utf8", "shard_layout.py", "--dataset", merged], build)
        # stage 6: the final English review, on the finished manifest; the manifest as it was is kept beside it
        R.run([sys.executable, "-X", "utf8", "apply_final_english.py", "--manifest", os.path.join(merged, "manifest.jsonl"),
               "--corrections", os.path.join(final_english, "corrections.jsonl"), "--out", os.path.join(merged, "manifest.jsonl"),
               "--keep-before", os.path.join(work, "final_english", "manifest_before.jsonl")], final_english)
        R.run([sys.executable, "-X", "utf8", os.path.join(HERE, "validate_part_a.py"), os.path.join(merged, "manifest.jsonl")], HERE)

    if "compare" in a.stages and not a.dry_run:
        print("\n== compare with the delivered dataset")
        same_bytes = lambda rel: open(os.path.join(merged, rel), "rb").read() == open(os.path.join(dataset, rel), "rb").read()
        same = same_bytes("manifest.jsonl")
        print(f"manifest.jsonl byte-identical: {same}")
        for corpus in ("recordings", "hiacc", "indicvoices"):
            ok = same_bytes(os.path.join("sources", corpus, "transcripts.jsonl"))
            same = same and ok
            print(f"sources/{corpus}/transcripts.jsonl byte-identical: {ok}")
        recs = [json.loads(l) for l in open(os.path.join(merged, "manifest.jsonl"), encoding="utf-8")]
        random.Random(1).shuffle(recs)
        ok = 0
        for r in recs[:200]:
            h = lambda root: hashlib.sha256(open(os.path.join(root, r["audio"]), "rb").read()).hexdigest()
            ok += h(merged) == h(dataset)
        print(f"audio of 200 sampled records byte-identical: {ok} of 200")
        if not same or ok != 200:
            sys.exit(1)
    elif "compare" in a.stages:
        print("\n== compare: skipped in --dry-run")


if __name__ == "__main__":
    main()
