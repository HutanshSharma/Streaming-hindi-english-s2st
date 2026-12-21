"""run_full: the real training runs, with the settings find_best chose.

    python main.py run_full --stage sft       supervised fine-tuning on the Bulbul pairs   -> work/runs/full_sft
    python main.py run_full --stage grpo      GRPO, starting from the supervised run       -> work/runs/full_grpo
    python main.py run_full --stage all       both, one after the other

Each stage ends by exporting a full checkpoint, <run>/export/model.safetensors, in the base checkpoint's exact
layout: that file is what ../run_model.py and the serving container load. Runs resume when started again.
"""
import json
import os

from finetuner_initial import settings as S
from finetuner_initial.common import grpo, model as M, sft
from finetuner_initial.find_best.run import latest_checkpoint, resolve_init

HERE = S.HERE / "run_full"
FROM_FIND_BEST = ("variant", "method", "lora_rank", "lora_scaling", "lora_on", "lr", "alpha", "entity_weight")


def stage_config(stage, toy=False):
    config = json.load(open(HERE / "config.json", encoding="utf-8"))
    cfg = dict(config[stage])
    best = S.HERE / "find_best" / f"best_{stage}.json"
    if config.get("use_find_best") and best.exists() and not toy:
        chosen = json.load(open(best))
        picked = {k: chosen["config"][k] for k in FROM_FIND_BEST if k in chosen["config"]}
        cfg.update(picked)
        print(f"{stage}: using find_best's trial '{chosen['trial']}': {picked}", flush=True)
    else:
        print(f"{stage}: using run_full/config.json as written (no find_best result applied)", flush=True)
    if toy:
        cfg.update({"max_steps": 4, "updates": 3, "batch_size": 2, "accumulate": 1, "eval_every": 2, "ckpt_every": 2,
                    "log_every": 1, "dev_pairs": 2, "generate_pairs": 2, "inputs_per_update": 1, "group": 2,
                    "micro_batch": 2, "tau": 2, "lora_rank": 4})
    return cfg


def run(stage, device="cuda", toy=False):
    done = {}
    if stage in ("sft", "all"):
        cfg, run_dir = stage_config("sft", toy), str(S.runs(toy) / "full_sft")
        lm = sft.train(cfg, run_dir, device, toy)
        done["sft"] = M.export(lm, f"{run_dir}/export/model.safetensors", toy=toy)
        print("exported", json.dumps(done["sft"]), flush=True)
        del lm
    if stage in ("grpo", "all"):
        cfg, run_dir = stage_config("grpo", toy), str(S.runs(toy) / "full_grpo")
        sft_cfg = stage_config("sft", toy)
        if cfg.get("init") == "run_full:sft":                    # the adapters must have the SFT run's shape
            for k in ("method", "lora_rank", "lora_scaling", "lora_on"):
                cfg[k] = sft_cfg[k]
        lm = grpo.train(resolve_init(cfg, toy), run_dir, device, toy)
        done["grpo"] = M.export(lm, f"{run_dir}/export/model.safetensors", toy=toy)
        print("exported", json.dumps(done["grpo"]), flush=True)
    return done


def export_run(run_name, step=None, device="cuda", toy=False):
    """Export any checkpoint of any run:  python main.py export --run find_sft_lora_lr1e-5 [--step 300]"""
    from safetensors.torch import load_file
    run_dir = str(S.runs(toy) / run_name)
    cfg = json.load(open(f"{run_dir}/run.json"))["config"]
    ckpt = f"{run_dir}/ckpt/step_{step}.safetensors" if step else latest_checkpoint(run_dir)
    if not ckpt or not os.path.exists(ckpt):
        raise SystemExit(f"no checkpoint found in {run_dir}/ckpt")
    lm, _ = sft.build(cfg, device, toy)
    M.load_trainable(lm, load_file(ckpt))
    name = os.path.basename(ckpt)[:-12]
    info = M.export(lm, f"{run_dir}/export/{name}/model.safetensors", toy=toy)
    print("exported", json.dumps(info))
    return info
