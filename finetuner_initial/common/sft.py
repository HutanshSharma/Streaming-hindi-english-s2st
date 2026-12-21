"""Supervised fine-tuning: teach the model the Bulbul pairs. Used by find_best (short runs) and run_full.

    train(cfg, run_dir)       cfg: see run_full/config.json ("sft")

A run folder holds everything the evidence gate asks for:
    run.json        the settings, the pairs variant and its manifest's sha256, the base checkpoint's size
    log.jsonl       one line per logged step: losses per stream, learning rate, gradient norm, frames/s, GPU GB
    eval.jsonl      dev loss per stream (and the quick generation scores) at every evaluation
    ckpt/step_N.safetensors   the trained weights (LoRA adapters, or the trained tensors for a full fine-tune)
    ckpt/state.pt   optimiser and scheduler state of the latest checkpoint, to resume
Run it again with the same folder to resume from the latest checkpoint.
"""
import hashlib
import json
import math
import os
import time

import torch
from safetensors.torch import load_file, save_file

from finetuner_initial import settings as S
from finetuner_initial.common import model as M
from finetuner_initial.common import pairs as P
from finetuner_initial.common.evaluate import dev_loss, quick_scores


def lr_at(step, cfg):
    """Linear warm-up, then cosine down to 10 % of the peak."""
    warm = max(1, int(cfg["warmup_share"] * cfg["max_steps"]))
    if step < warm:
        return cfg["lr"] * (step + 1) / warm
    t = (step - warm) / max(1, cfg["max_steps"] - warm)
    return cfg["lr"] * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * t)))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def build(cfg, device, toy=False, weights=None):
    lm = M.load_lm(weights, device, toy=toy)
    params = M.make_trainable(lm, cfg["method"], cfg.get("lora_rank", 128), cfg.get("lora_scaling", 2.0),
                              cfg.get("lora_on", "all"))
    return lm, params


def checkpoint_meta(cfg):
    """What a reader of the checkpoint file needs to rebuild the adapters (safetensors metadata: strings)."""
    return {"format": "pt", "method": str(cfg["method"]), "lora_rank": str(cfg.get("lora_rank", 128)),
            "lora_scaling": str(cfg.get("lora_scaling", 2.0)), "lora_on": str(cfg.get("lora_on", "all"))}


def save_checkpoint(lm, run_dir, step, extra, cfg=None):
    os.makedirs(f"{run_dir}/ckpt", exist_ok=True)
    save_file(M.trainable_state(lm), f"{run_dir}/ckpt/step_{step}.safetensors",
              metadata=checkpoint_meta(cfg) if cfg else {"format": "pt"})
    torch.save(dict(extra, step=step), f"{run_dir}/ckpt/state.pt.part")
    os.replace(f"{run_dir}/ckpt/state.pt.part", f"{run_dir}/ckpt/state.pt")


def train(cfg, run_dir, device="cuda", toy=False, lm=None, params=None):
    os.makedirs(run_dir, exist_ok=True)
    torch.manual_seed(cfg["seed"])
    train_set = P.Pairs(cfg["variant"], "train", exclude=cfg.get("exclude", ["garbled", "text_in_heldout"]),
                        limit=cfg.get("limit_train"), seed=cfg["seed"], max_frames=cfg.get("max_frames"))
    dev_set = P.Pairs(cfg["variant"], "dev", exclude=["garbled"], limit=cfg.get("dev_pairs", 64), seed=0,
                      max_frames=cfg.get("max_frames"))
    if lm is None:
        lm, params = build(cfg, device, toy)
    n_train = sum(p.numel() for p in params)
    opt = torch.optim.AdamW(params, lr=cfg["lr"], betas=(0.9, 0.95), weight_decay=cfg["weight_decay"])

    step = 0
    if os.path.exists(f"{run_dir}/ckpt/state.pt"):
        state = torch.load(f"{run_dir}/ckpt/state.pt", map_location="cpu")
        step = state["step"]
        M.load_trainable(lm, load_file(f"{run_dir}/ckpt/step_{step}.safetensors"))
        opt.load_state_dict(state["optimizer"])
        print(f"resumed from step {step}", flush=True)
    else:
        manifest = S.CODES / cfg["variant"] / "train.jsonl"
        with open(f"{run_dir}/run.json", "w", encoding="utf-8") as f:
            json.dump({"stage": "sft", "config": cfg, "trained_parameters": n_train,
                       "train_pairs": len(train_set), "excluded_pairs": train_set.n_excluded,
                       "skipped_pairs": train_set.n_skipped, "dev_pairs": len(dev_set),
                       "pairs_manifest": str(manifest), "pairs_manifest_sha256": sha256(manifest),
                       "base_weights": "toy model" if toy else str(S.BASE_WEIGHTS),
                       "base_weights_bytes": None if toy else os.path.getsize(S.BASE_WEIGHTS),
                       "bulbul": S.BULBUL, "torch": torch.__version__,
                       "gpu": torch.cuda.get_device_name(0) if device == "cuda" else "cpu"}, f, indent=1)
    print(f"sft: {len(train_set)} train pairs ({train_set.n_excluded} excluded, {train_set.n_skipped} skipped), "
          f"{n_train / 1e6:.1f} M trained parameters, steps {step} -> {cfg['max_steps']}", flush=True)

    stream = P.batches(train_set, cfg["batch_size"], cfg["seed"])
    for _ in range(step):                                    # same batch order after a resume
        next(stream)
    accum = cfg.get("accumulate", 1)
    micro = math.ceil(cfg["batch_size"] / accum)
    lm.train()
    t0, frames_seen = time.time(), 0
    while step < cfg["max_steps"]:
        idx = next(stream)
        for g in opt.param_groups:
            g["lr"] = lr_at(step, cfg)
        opt.zero_grad(set_to_none=True)
        parts_sum, n_micro = {}, 0
        for a in range(0, len(idx), micro):
            codes = P.collate([train_set.grid(i) for i in idx[a:a + micro]]).to(device)
            loss, parts = M.losses(lm, codes, cfg["text_pad_weight"], cfg["semantic_weight"])
            (loss * len(idx[a:a + micro]) / len(idx)).backward()
            frames_seen += int((codes[:, 0] != S.ZERO).sum())
            for k, v in parts.items():
                parts_sum[k] = parts_sum.get(k, 0.0) + v
            n_micro += 1
        grad_norm = float(torch.nn.utils.clip_grad_norm_(params, cfg["clip_grad"]))
        if not math.isfinite(grad_norm):
            raise RuntimeError(f"gradient is not finite at step {step}: lower the learning rate")
        opt.step()
        step += 1

        if step % cfg["log_every"] == 0 or step == 1:
            row = {"step": step, **{k: round(v / n_micro, 4) for k, v in parts_sum.items()},
                   "lr": lr_at(step - 1, cfg), "grad_norm": round(grad_norm, 3),
                   "frames_per_s": round(frames_seen / (time.time() - t0)),
                   "gpu_gb": round(torch.cuda.max_memory_allocated() / 1e9, 1) if device == "cuda" else 0}
            with open(f"{run_dir}/log.jsonl", "a") as f:
                f.write(json.dumps(row) + "\n")
            print(json.dumps(row), flush=True)
        if step % cfg["eval_every"] == 0 or step == cfg["max_steps"]:
            row = {"step": step, **dev_loss(lm, dev_set, device, cfg["text_pad_weight"], cfg["semantic_weight"],
                                            cfg.get("dev_batch", 8))}
            if cfg.get("generate_pairs") and (step == cfg["max_steps"] or not cfg.get("generate_last_only")):
                row.update(quick_scores(lm, dev_set, cfg["generate_pairs"], device, seed=0))
            with open(f"{run_dir}/eval.jsonl", "a") as f:
                f.write(json.dumps(row) + "\n")
            print("dev", json.dumps(row), flush=True)
            lm.train()
            t0, frames_seen = time.time(), 0                 # the speed in the log counts training time only
        if step % cfg["ckpt_every"] == 0 or step == cfg["max_steps"]:
            save_checkpoint(lm, run_dir, step, {"optimizer": opt.state_dict()}, cfg)
    lm.eval()
    return lm
