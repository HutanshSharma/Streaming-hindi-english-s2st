"""Fine-tune the base checkpoint on our Hindi -> English pairs. One entry point; README.md has the details.

    python main.py prepare [--variant lag2.0]     build the token grids of a placement variant (once per variant)
    python main.py prepare_tracks --name A --tracks DIR   the same from a pair set built by build_pairs.py
    python main.py check                          format check on the base model: run before any training
    python main.py smoke                          50 training steps on 20 pairs, prints the loss, saves and reloads
    python main.py find_best --stage sft --round 1   short trial runs, round 1: the learning rate
    python main.py find_best --stage sft --round 2   round 2: the English delay  [--lr X: the rate you chose]
    python main.py report --stage sft             graphs and table of the trial runs (one HTML page)
    python main.py run_full --stage sft           the full supervised run with the best settings, then export
    python main.py find_best --stage grpo         short GRPO trials: alpha (latency knob), learning rate
    python main.py run_full --stage grpo          the full GRPO run, then export
    python main.py export --run NAME [--step N]   export any checkpoint as a full model.safetensors
    python main.py reload --checkpoint FILE       reload a saved checkpoint with moshi's own loader

Every path is an argument (before or after the command); without them the defaults are relative to --root:
    --root      project folder                        default: the folder that holds finetuner_initial/
    --work      where grids, runs and exports go      default: finetuner_initial/work
    --weights   base checkpoint (model.safetensors)   default: <root>/sarvam-base-checkpoint/model.safetensors
    --upstream  folder with config.json, the tokenizer and the Mimi weights   default: <root>/hibiki-zero-upstream
    (prepare only: --hindi-manifest, --hindi-audio, --clips, --split)

Nothing is downloaded: HF_HUB_OFFLINE=1 is set unless you set it yourself, and no access token is read.
Add --toy to any command to run it with a tiny random model on a few pairs: it tests the code path in a
minute, without the 6 GB checkpoint (it learns nothing).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("HF_HUB_OFFLINE", "1")         # local model files only
if os.name == "nt":                                  # Windows: no Triton for torch.compile; small GPUs
    os.environ.setdefault("NO_TORCH_COMPILE", "1")
    os.environ.setdefault("NO_CUDA_GRAPH", "1")

PATHS = {"root": "FT_ROOT", "work": "FT_WORK", "weights": "FT_WEIGHTS", "upstream": "FT_UPSTREAM",
         "hindi_manifest": "FT_HINDI_MANIFEST", "hindi_audio": "FT_HINDI_AUDIO", "clips": "FT_CLIPS",
         "split": "FT_SPLIT"}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    shared = argparse.ArgumentParser(add_help=False)     # accepted before and after the command
    shared.add_argument("--device", default=argparse.SUPPRESS)
    shared.add_argument("--toy", action="store_true", default=argparse.SUPPRESS,
                        help="tiny random model, a few pairs: tests the code only")
    for name in PATHS:
        shared.add_argument("--" + name.replace("_", "-"), default=argparse.SUPPRESS, metavar="PATH")

    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                parents=[shared])
    sub = p.add_subparsers(dest="command", required=True)

    a = sub.add_parser("prepare", help="build token grids", parents=[shared])
    a.add_argument("--variant", nargs="+", default=["lag2.0"], help="names from variants.json, or 'all'")
    a.add_argument("--parts", nargs="+", default=["dev", "test", "train"])
    a.add_argument("--limit", type=int, help="only the first N records of each part")

    a = sub.add_parser("prepare_tracks", help="build token grids from a pair set made by build_pairs.py",
                       parents=[shared])
    a.add_argument("--name", required=True, help="name of the pair set; it becomes a --variant")
    a.add_argument("--tracks", required=True, help="folder with pairs_manifest.jsonl and en_tracks/")
    a.add_argument("--part", choices=("train", "dev", "test"), default="train")
    a.add_argument("--held-out", help="text file of the record ids kept for evaluation (needed for --part train)")
    a.add_argument("--cannot-judge", help="audit_cannot_judge.csv: records marked garbled, left out of training")
    a.add_argument("--limit", type=int, help="only the first N records")

    a = sub.add_parser("check", help="format check on the base model", parents=[shared])
    a.add_argument("--variant", default="A")
    a.add_argument("--pairs", type=int, default=8)
    a.add_argument("--batch", type=int, default=4, help="clips generated at once (1 on an 8 GB GPU)")

    a = sub.add_parser("smoke", help="50-step smoke test: prints the loss, saves, reloads", parents=[shared])
    a.add_argument("--steps", type=int, default=50)
    a.add_argument("--pairs", type=int, default=20, help="train pairs used")
    a.add_argument("--batch", type=int, default=4)
    a.add_argument("--lr", type=float, default=1e-4, help="high on purpose, so a fall shows in 50 steps")
    a.add_argument("--rank", type=int, help="LoRA rank (default: run_full/config.json, 128)")
    a.add_argument("--method", choices=("lora", "full"))
    a.add_argument("--max-seconds", type=float, help="only pairs up to this length (small GPUs)")

    a = sub.add_parser("find_best", help="short trial runs", parents=[shared])
    a.add_argument("--stage", choices=("sft", "grpo"), default="sft")
    a.add_argument("--round", type=int, help="run only this round of grid.json (default: every round, in order)")
    a.add_argument("--lr", type=float, help="learning rate for the trials that take round 1's best (\"lr\": \"best\")")
    a.add_argument("--only", nargs="+", help="run only these trials")

    a = sub.add_parser("report", help="graphs and table of the trial runs", parents=[shared])
    a.add_argument("--stage", choices=("sft", "grpo"), default="sft")

    a = sub.add_parser("run_full", help="the full runs", parents=[shared])
    a.add_argument("--stage", choices=("sft", "grpo", "all"), default="sft")

    a = sub.add_parser("export", help="export a checkpoint as model.safetensors", parents=[shared])
    a.add_argument("--run", required=True)
    a.add_argument("--step", type=int)

    a = sub.add_parser("reload", help="reload a saved checkpoint with moshi's loader", parents=[shared])
    a.add_argument("--checkpoint", required=True, help="export/model.safetensors or ckpt/step_N.safetensors")
    a.add_argument("--variant", default="A")
    a.add_argument("--pairs", type=int, default=8, help="dev pairs the loss is computed on")
    a.add_argument("--batch", type=int, default=4)
    a.add_argument("--scaling", type=float, help="LoRA scaling, if the adapter file does not record it")
    a.add_argument("--max-seconds", type=float, help="only pairs up to this length (small GPUs)")
    args = p.parse_args()
    device, toy = getattr(args, "device", "cuda"), getattr(args, "toy", False)

    for name, env in PATHS.items():                      # before finetuner_initial.settings is imported
        if getattr(args, name, None):
            os.environ[env] = os.path.abspath(getattr(args, name))

    import torch
    if device == "cuda" and not torch.cuda.is_available():
        sys.exit("no GPU found (pass --device cpu only with --toy)")
    from finetuner_initial import settings as S

    if args.command == "prepare":
        from finetuner_initial.common import pairs
        names = list(pairs.variants()) if args.variant == ["all"] else args.variant
        for name in names:
            pairs.prepare(name, args.parts, device, args.limit)
    elif args.command == "prepare_tracks":
        from finetuner_initial.common import tracks
        tracks.prepare(args.name, args.tracks, args.part, args.held_out, args.cannot_judge, device, args.limit)
    elif args.command == "check":
        from finetuner_initial.common import check
        os.makedirs(S.WORK, exist_ok=True)
        check.run(args.variant, args.pairs, device, toy, out=S.WORK / f"format_check_{args.variant}.json",
                  batch=args.batch)
    elif args.command == "smoke":
        from finetuner_initial.common import smoke
        result = smoke.run(args.steps, args.pairs, args.batch, args.lr, device, toy, args.rank, args.method,
                           args.max_seconds)
        sys.exit(0 if result["passed"] else 1)
    elif args.command == "find_best":
        from finetuner_initial.find_best.run import run
        run(args.stage, device, toy, args.only, args.round, args.lr)
    elif args.command == "report":
        from finetuner_initial.common import report
        report.write(args.stage, toy)
    elif args.command == "run_full":
        from finetuner_initial.run_full.run import run
        run(args.stage, device, toy)
    elif args.command == "export":
        from finetuner_initial.run_full.run import export_run
        export_run(args.run, args.step, device, toy)
    elif args.command == "reload":
        from finetuner_initial.common import reload
        reload.run(args.checkpoint, args.variant, args.pairs, device, toy, args.scaling, args.batch,
                   int(args.max_seconds * S.FPS) if args.max_seconds else None)


if __name__ == "__main__":
    main()
