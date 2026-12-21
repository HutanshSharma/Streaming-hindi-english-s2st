"""find_best: short trial runs that choose the settings for the full run.

    python main.py find_best --stage sft --round 1     round 1: the learning rate (5 runs, the current English delay)
    python main.py report --stage sft                  graphs and the table: look, and choose the learning rate
    python main.py find_best --stage sft --round 2     round 2: the English delay, at round 1's learning rate
                                 [--lr 1e-5]           (or at the learning rate you chose from the graphs)
    python main.py report --stage sft
    python main.py find_best --stage grpo              alpha (the latency knob) and the learning rate of the RL stage

The trials are listed in find_best/grid.json. Each one trains briefly (500 steps, or 60 GRPO updates), is scored
on dev clips, and ends up as one row of find_best/results_<stage>.csv. The best row is written to
find_best/best_<stage>.json and run_full picks it up. Finished trials are skipped when you run it again, so you
can add trials to grid.json and re-run. Without --round every round runs, in order.

Two rounds rather than every learning rate with every delay: the two barely interact, so 5 + 4 runs tell what
a 5 x 5 grid would. Trials with different delays have different targets, so their losses cannot be compared;
they are compared on what the model generates (BLEU against latency).

The score is read off the model's text stream on dev clips (no speech recognition), so it is a quick guide for
ranking trials, not the reported result. Differences under about 1 BLEU or 0.2 s are noise: confirm the top two
or three with ../run_model.py + ../score_test.py before the full run.
"""
import csv
import gc
import glob
import json
import os

import torch

from finetuner_initial import settings as S
from finetuner_initial.common import grpo, sft

HERE = S.HERE / "find_best"
COLUMNS = ["name", "round", "score", "text_bleu", "text_laal", "first_word_lag", "end_offset", "words_vs_reference",
           "ended_by_itself", "dev_loss", "dev_text_words", "dev_semantic", "dev_acoustic", "variant", "method", "lr",
           "alpha", "steps", "run"]


def last_line(path):
    rows = [json.loads(line) for line in open(path)] if os.path.exists(path) else []
    return rows[-1] if rows else {}


def latest_checkpoint(run_dir):
    files = glob.glob(f"{run_dir}/ckpt/step_*.safetensors")
    return max(files, key=lambda f: int(os.path.basename(f)[5:-12])) if files else None


def resolve_init(cfg, toy=False):
    """"run_full:sft" -> the latest checkpoint of the full supervised run."""
    if cfg.get("init") == "run_full:sft":
        ckpt = latest_checkpoint(S.runs(toy) / "full_sft")
        if ckpt is None:
            raise SystemExit("GRPO starts from the supervised run: run  python main.py run_full --stage sft  first "
                             "(or set \"init\" in the config to a ckpt/step_N.safetensors, or to null for the base model)")
        cfg["init"] = ckpt
    return cfg


def out_dir(toy=False):
    return S.WORK / "toy" if toy else HERE                # a toy run never touches the real results


def trial_dir(stage, name, toy=False):
    return str(S.runs(toy) / f"find_{stage}_{name}")


def trial_row(stage, trial, cfg, grid, toy=False):
    """One row of the results table, from the trial's last evaluation."""
    run_dir = trial_dir(stage, trial["name"], toy)
    ev = last_line(f"{run_dir}/eval.jsonl")
    bleu, laal = ev.get("text_bleu") or 0.0, ev.get("text_laal")
    return {"name": trial["name"], "round": trial.get("round", 1),
            "score": round(bleu - grid["latency_weight"] * (laal if laal is not None else 99), 2),
            "variant": cfg["variant"], "method": cfg["method"], "lr": cfg["lr"], "alpha": cfg.get("alpha"),
            "steps": cfg["max_steps" if stage == "sft" else "updates"], "run": run_dir,
            **{k: ev.get(k) for k in COLUMNS if k in ev}}


def run(stage, device="cuda", toy=False, only=None, round_=None, lr=None):
    grid = json.load(open(HERE / "grid.json", encoding="utf-8"))
    base, trials = grid[stage]["base"], grid[stage]["trials"]
    steps_key = "max_steps" if stage == "sft" else "updates"
    chosen = [t for t in trials if (not only or t["name"] in only) and (round_ is None or t.get("round", 1) == round_)]
    if not chosen:
        raise SystemExit(f"no trial of grid.json matches (stage {stage}, round {round_}, only {only})")
    missing = sorted({t.get("variant", base["variant"]) for t in chosen
                      if not (S.CODES / t.get("variant", base["variant"]) / "train.jsonl").exists()})
    if missing:                                           # before hours of training, not after
        raise SystemExit(f"no token grids for {missing}: run  python main.py prepare --variant {' '.join(missing)}")

    results = []
    for trial in sorted(trials, key=lambda t: t.get("round", 1)):
        run_dir = trial_dir(stage, trial["name"], toy)
        cfg = {**base, **{k: v for k, v in trial.items() if k not in ("name", "round")}}
        saved = f"{run_dir}/trial_config.json"
        if cfg.get("lr") == "best":
            same = [r for r in results if r["variant"] == base["variant"] and r["method"] == cfg["method"]]
            if os.path.exists(saved) and not (lr and trial in chosen):
                cfg["lr"] = json.load(open(saved))["lr"]          # a started trial keeps its learning rate
            elif lr:
                cfg["lr"] = lr
            elif same:
                cfg["lr"] = max(same, key=lambda r: r["score"])["lr"]
            elif trial in chosen:
                raise SystemExit(f"trial {trial['name']} takes the best learning rate of the earlier round, but no "
                                 f"trial on {base['variant']} with method {cfg['method']} has finished: run "
                                 f"--round {trial.get('round', 1) - 1} first, or pass --lr")
            else:
                continue
        if toy:
            cfg.update({steps_key: 4, "batch_size": 2, "accumulate": 1, "eval_every": 2, "ckpt_every": 4, "log_every": 1,
                        "dev_pairs": 2, "generate_pairs": 2, "inputs_per_update": 1, "group": 2, "micro_batch": 2,
                        "tau": 2, "lora_rank": 4, "init": None})
        finished = last_line(f"{run_dir}/eval.jsonl").get("step" if stage == "sft" else "update") == cfg[steps_key]
        if not finished:
            if trial not in chosen:
                continue
            print(f"\n=== round {trial.get('round', 1)}, trial {trial['name']}: "
                  f"{json.dumps({k: cfg[k] for k in ('variant', 'method', 'lr', 'alpha') if k in cfg})}", flush=True)
            os.makedirs(run_dir, exist_ok=True)
            with open(saved, "w") as f:
                json.dump(cfg, f, indent=1)
            if stage == "sft":
                lm = sft.train(cfg, run_dir, device, toy)
            else:
                lm = grpo.train(resolve_init(cfg, toy), run_dir, device, toy)
            del lm
            gc.collect()
            if device == "cuda":
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
        elif not os.path.exists(saved):
            with open(saved, "w") as f:
                json.dump(cfg, f, indent=1)
        results.append(trial_row(stage, trial, cfg, grid, toy))

    results.sort(key=lambda r: -r["score"])
    os.makedirs(out_dir(toy), exist_ok=True)
    with open(out_dir(toy) / f"results_{stage}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        w.writeheader()
        w.writerows(results)
    best = results[0]
    best_cfg = json.load(open(f"{best['run']}/trial_config.json"))
    with open(out_dir(toy) / f"best_{stage}.json", "w") as f:
        json.dump({"trial": best["name"], "score": best["score"], "config": best_cfg}, f, indent=1)
    print(f"\n{'round':>5} {'trial':20} {'score':>7} {'BLEU':>6} {'LAAL':>6} {'1st word':>8} {'end off':>8} {'dev loss':>8}")
    for r in results:
        print(f"{r['round']:5} {r['name']:20} {r['score']:7.2f} {r.get('text_bleu') or 0:6.2f} {r.get('text_laal') or 0:6.2f} "
              f"{r.get('first_word_lag') or 0:8.2f} {r.get('end_offset') or 0:8.2f} {r.get('dev_loss') or 0:8.3f}")
    print(f"\nbest: {best['name']}  ->  {out_dir(toy) / f'best_{stage}.json'}" + ("" if toy else "  (run_full uses it)"))
    print(f"graphs:  python main.py report --stage {stage}")
    return results
