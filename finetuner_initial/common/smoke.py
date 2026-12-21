"""The smoke test: a short training run on a few pairs that prints the loss, then saves and reloads.

    python main.py smoke                      50 steps on 20 train pairs, batch 4
    python main.py smoke --steps 50 --pairs 20 --batch 4 --lr 1e-4

It runs the real training loop (the one find_best and run_full use) with the settings of run_full/config.json,
except: few pairs, the loss logged and printed at every step, no generation, and a learning rate of 1e-4 so that
a fall shows within 50 steps (the training runs use 1e-5 or less). Then it

    1. saves the LoRA adapter (ckpt/step_N.safetensors) and exports the full checkpoint (export/model.safetensors),
    2. reloads each with the moshi package's own loader (common/reload.py),
    3. compares the loss of the reloaded models with the trained model's on the same dev pairs.

It passes when the loss is finite, the mean over the last pass through the pairs is below the first pass's, and both
reloaded models give the trained model's loss (within 0.1: the saved weights are bf16, the trained ones float32).
Everything is written to work/runs/smoke_<time>/ (log.jsonl has the loss of every step; smoke.json the verdict).
"""
import gc
import json
import math
import time

import torch

from finetuner_initial import settings as S
from finetuner_initial.common import model as M
from finetuner_initial.common import reload as R
from finetuner_initial.common import sft


def _free(device):
    gc.collect()
    if device == "cuda":
        torch.cuda.empty_cache()


def run(steps=50, pairs=20, batch=4, lr=1e-4, device="cuda", toy=False, rank=None, method=None, max_seconds=None):
    cfg = dict(json.load(open(S.HERE / "run_full" / "config.json", encoding="utf-8"))["sft"])
    cfg.update(max_steps=steps, limit_train=pairs, batch_size=batch, accumulate=1, lr=lr, warmup_share=0.1,
               log_every=1, eval_every=steps, ckpt_every=steps, dev_pairs=min(pairs, 8), dev_batch=batch,
               generate_pairs=0)
    if rank:
        cfg["lora_rank"] = rank
    if method:
        cfg["method"] = method
    if toy:
        cfg["lora_rank"] = 4
    if max_seconds:
        cfg["max_frames"] = int(max_seconds * S.FPS)
    run_dir = S.runs(toy) / f"smoke_{time.strftime('%Y%m%d_%H%M%S')}"
    print(f"smoke test: {steps} steps, {pairs} pairs, batch {batch}, {cfg['method']}"
          + (f" rank {cfg['lora_rank']} scaling {cfg['lora_scaling']} on {cfg['lora_on']}" if cfg["method"] == "lora" else "")
          + f", lr {lr}  ->  {run_dir}", flush=True)

    lm = sft.train(cfg, str(run_dir), device, toy)
    log = [json.loads(line) for line in open(run_dir / "log.jsonl")]
    loss = [row["loss"] for row in log]
    n_pairs = json.load(open(run_dir / "run.json"))["train_pairs"]
    k = max(1, min(len(loss) // 2, math.ceil(n_pairs / batch)))      # one pass over the pairs: both means cover the same pairs
    first, last = sum(loss[:k]) / k, sum(loss[-k:]) / k
    trained = [json.loads(line) for line in open(run_dir / "eval.jsonl")][-1]["dev_loss"]

    export = run_dir / "export" / "model.safetensors"
    M.export(lm, export, toy=toy)
    del lm
    _free(device)

    reloaded = {}
    forms = [("full checkpoint", export)]
    if cfg["method"] == "lora" and cfg.get("lora_on", "all") == "all" and not toy:
        forms.append(("LoRA adapter", run_dir / "ckpt" / f"step_{steps}.safetensors"))
    for name, path in forms:
        print(f"\nreloading the {name}: {path}", flush=True)
        info = R.run(path, cfg["variant"], cfg["dev_pairs"], device, toy, batch=batch, max_frames=cfg.get("max_frames"))
        reloaded[name] = info["dev_loss"]
        _free(device)

    finite = all(math.isfinite(x) for x in loss)
    fell = last < first
    same = all(abs(v - trained) < 0.1 for v in reloaded.values())
    result = {"steps": steps, "loss_first_steps": round(first, 4), "loss_last_steps": round(last, 4),
              "dev_loss_trained_model": trained, "dev_loss_reloaded": reloaded,
              "loss_finite": finite, "loss_fell": fell, "reload_matches": same, "passed": finite and fell and same,
              "config": cfg}
    with open(run_dir / "smoke.json", "w") as f:
        json.dump(result, f, indent=1)
    print(f"\nloss, mean of the first {k} steps: {first:.4f}   mean of the last {k}: {last:.4f}   "
          f"{'fell' if fell else 'DID NOT FALL'}")
    print(f"dev loss of the trained model: {trained:.4f}")
    for name, v in reloaded.items():
        print(f"dev loss after reloading the {name}: {v:.4f}   {'same' if abs(v - trained) < 0.1 else 'DIFFERENT'}")
    print("\nSMOKE TEST " + ("PASSED" if result["passed"] else "FAILED") + f"   ({run_dir / 'smoke.json'})")
    return result
