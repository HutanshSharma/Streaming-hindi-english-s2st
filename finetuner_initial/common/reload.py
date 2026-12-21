"""Reload a saved checkpoint with the moshi package's own loader, to prove that it loads.

    python main.py reload --checkpoint work/runs/<run>/export/model.safetensors     a full (merged) checkpoint
    python main.py reload --checkpoint work/runs/<run>/ckpt/step_N.safetensors      a LoRA adapter file

Two forms are saved by training, and both go through moshi.models.loaders.get_moshi_lm:

- full checkpoint (export/model.safetensors): same tensor names, shapes and dtypes as the base file, LoRA merged
  in. Loaded as  get_moshi_lm(file, lm_kwargs=config) : exactly how the base checkpoint is loaded.
- LoRA adapter (ckpt/step_N.safetensors): only the lora_A / lora_B weights, rank and scaling in the file's
  metadata. Loaded as  get_moshi_lm(base file, lm_kwargs=config + {lora, lora_rank, lora_scaling},
  lora_weights=file, fuse_lora=True). The library puts an adapter on every linear layer of the model and needs
  all of them in the file, so this form loads only when training used "lora_on": "all" (the default).

After loading, the loss on a few dev pairs is printed: a model that loaded wrongly gives a loss far from the
one training reported.
"""
import copy
import os

import torch

from finetuner_initial import settings as S
from finetuner_initial.common import model as M
from finetuner_initial.common import pairs as P
from finetuner_initial.common.evaluate import dev_loss


def describe(path):
    """What kind of checkpoint file this is, read from its header only."""
    from safetensors import safe_open
    with safe_open(str(path), "pt") as f:
        keys = list(f.keys())
        meta = f.metadata() or {}
        a_keys = [k for k in keys if k.endswith(".lora_A.weight")]
        rank = f.get_slice(a_keys[0]).get_shape()[0] if a_keys else None
    if a_keys:
        kind = "adapter"
    elif "text_emb.weight" in keys:
        kind = "full"
    else:
        kind = "trained tensors"
    return {"kind": kind, "tensors": len(keys), "lora_rank": rank, "lora_on": meta.get("lora_on"),
            "lora_scaling": float(meta["lora_scaling"]) if meta.get("lora_scaling") else None,
            "bytes": os.path.getsize(path)}


def load(path, device="cuda", toy=False, scaling=None):
    """The checkpoint as a frozen bf16 model, loaded by the library's loader. Returns (model, description)."""
    from moshi.models import loaders
    info = describe(path)
    kwargs = copy.deepcopy(M.lm_config())
    overrides = dict(M.TOY) if toy else {}
    if os.environ.get("FT_CONTEXT"):
        overrides["context"] = int(os.environ["FT_CONTEXT"])
    if info["kind"] == "full":
        lm = loaders.get_moshi_lm(str(path), lm_kwargs=kwargs, device=device, dtype=torch.bfloat16,
                                  lm_kwargs_overrides=overrides)
    elif info["kind"] == "adapter":
        if toy:
            raise SystemExit("an adapter needs the base checkpoint under it; the toy model has none on disk")
        if info["lora_on"] not in (None, "all"):
            raise SystemExit(f"this adapter was trained with lora_on = {info['lora_on']!r}: the library's LoRA loader "
                             "needs an adapter on every linear layer (lora_on = 'all'). Use the exported full "
                             "checkpoint of this run instead (python main.py export --run NAME).")
        info["lora_scaling"] = scaling or info["lora_scaling"] or 2.0
        kwargs.update(lora=True, lora_rank=info["lora_rank"], lora_scaling=info["lora_scaling"])
        lm = loaders.get_moshi_lm(str(S.BASE_WEIGHTS), lm_kwargs=kwargs, device=device, dtype=torch.bfloat16,
                                  lora_weights=str(path), fuse_lora=True, lm_kwargs_overrides=overrides)
    else:
        raise SystemExit("this file holds only the trained tensors of a full fine-tune; export it first "
                         "(python main.py export --run NAME) and reload the export")
    with torch.no_grad():
        lm.text_emb.weight[S.EOS] = lm.text_emb.weight[S.PAD]      # as the inference loader does
    for p in lm.parameters():
        p.requires_grad_(False)
    return lm.eval(), info


def run(checkpoint, variant="lag2.0", pairs=8, device="cuda", toy=False, scaling=None, batch=4, max_frames=None):
    lm, info = load(checkpoint, device, toy, scaling)
    dev = P.Pairs(variant, "dev", exclude=["garbled"], limit=pairs, seed=0, max_frames=max_frames)
    with torch.no_grad():
        loss = dev_loss(lm, dev, device, batch_size=batch)
    info.update(checkpoint=str(checkpoint), parameters=sum(p.numel() for p in lm.parameters()),
                dev_pairs=len(dev), **loss)
    print(f"loaded with moshi's loader: {info['kind']} checkpoint, {info['tensors']} tensors in the file, "
          f"{info['parameters'] / 1e9:.2f} B parameters in the model"
          + (f", LoRA rank {info['lora_rank']} scaling {info['lora_scaling']} fused" if info["kind"] == "adapter" else ""))
    print(f"loss on {len(dev)} dev pairs: {loss['dev_loss']:.4f}  (text {loss['dev_text']:.4f}, audio {loss['dev_audio']:.4f})")
    del lm
    return info
