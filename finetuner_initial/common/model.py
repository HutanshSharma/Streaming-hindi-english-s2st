"""The model side: load the checkpoint, choose what trains (LoRA or everything), the loss, save and export.

- Frozen weights stay in bf16, as in the checkpoint. Trained weights are float32 (a bf16 weight cannot hold an
  update of 1e-6 x gradient), and the forward pass runs under bf16 autocast.
- LoRA uses the moshi package's own LoRALinear, so its adapters are the ones that package can load; B starts
  at zero, so step 0 is exactly the base model.
- The inference loader makes the text EOS embedding equal to the PAD embedding ("sometimes the model samples
  the EOS too early, which we want to ignore"). The same is done here in memory, so training, rollouts and
  inference agree. Embeddings are never trained and export never writes them, so the exported file keeps the
  checkpoint's own embedding rows.
- export() writes a model.safetensors with exactly the checkpoint's tensor names, shapes and dtypes: every
  tensor that was not trained is copied from the base file, LoRA is merged in as W + scaling x B.A.
"""
import contextlib
import copy
import json
import math
import os

import torch
import torch.nn.functional as F
from safetensors.torch import load_file, save_file

from finetuner_initial import settings as S

TOY = {"dim": 64, "num_heads": 4, "num_layers": 2, "depformer_dim": 32, "depformer_num_heads": 4,
       "depformer_num_layers": 1, "context": 400}          # a tiny random model, to test the code paths


def lm_config():
    cfg = json.load(open(S.UPSTREAM / "config.json"))
    return {k: v for k, v in cfg.items() if k not in ("model_type", "lm_gen_config", "mimi_name", "tokenizer_name",
                                                       "moshi_name", "model_id")}


def load_lm(weights=None, device="cuda", toy=False, gradient_checkpointing=True):
    """The language model with the base (or another full) checkpoint, frozen, in bf16, eval mode."""
    from moshi.models import loaders
    overrides = {"gradient_checkpointing": gradient_checkpointing}
    if os.environ.get("FT_CONTEXT"):                       # a shorter attention cache, for small GPUs (frames)
        overrides["context"] = int(os.environ["FT_CONTEXT"])
    if toy:
        overrides.update(TOY)
    filename = str(weights) if weights else (None if toy else str(S.BASE_WEIGHTS))
    lm = loaders.get_moshi_lm(filename, lm_kwargs=copy.deepcopy(lm_config()),
                              device=device, dtype=torch.bfloat16, lm_kwargs_overrides=overrides)
    with torch.no_grad():
        lm.text_emb.weight[S.EOS] = lm.text_emb.weight[S.PAD]      # as the inference loader does (see top)
    for p in lm.parameters():
        p.requires_grad_(False)
    return lm.eval()


def lora_targets(lm, where):
    """where: "all" (every linear layer of the model, as moshi-finetune does; the only choice whose adapter
    file the library's own LoRA loader accepts), "temporal" (the main transformer) or "temporal+depth"."""
    if where == "all":
        return [("", lm)]
    targets = [("transformer", lm.transformer)]
    if where == "temporal+depth":
        targets.append(("depformer", lm.depformer))
    elif where != "temporal":
        raise ValueError(f"lora_on must be 'all', 'temporal' or 'temporal+depth', not {where!r}")
    return targets


def make_trainable(lm, method, rank=128, scaling=2.0, lora_on="all"):
    """method "lora": adapters on every linear layer of the chosen part of the model.
    method "full": every weight except the embeddings. Returns the list of trained parameters (float32)."""
    from moshi.modules.lora import LoRALinear, replace_all_linear_with_lora
    if method == "lora":
        for _, module in lora_targets(lm, lora_on):
            replace_all_linear_with_lora(module, rank, scaling)
        for m in lm.modules():
            if isinstance(m, LoRALinear):
                for lin, init in ((m.lora_A, None), (m.lora_B, 0.0)):
                    lin.weight.data = lin.weight.data.float()
                    if init is None:
                        torch.nn.init.kaiming_uniform_(lin.weight, a=math.sqrt(5))
                    else:
                        torch.nn.init.zeros_(lin.weight)
                    lin.weight.requires_grad_(True)
    elif method == "full":
        frozen = ("emb.", "text_emb.", "depformer_emb.", "depformer_text_emb.")
        for name, p in lm.named_parameters():
            if not name.startswith(frozen):
                p.data = p.data.float()
                p.requires_grad_(True)
    else:
        raise ValueError(f"method must be 'lora' or 'full', not {method!r}")
    return [p for p in lm.parameters() if p.requires_grad]


def trainable_state(lm):
    return {n: p.detach().cpu() for n, p in lm.named_parameters() if p.requires_grad}


def load_trainable(lm, state):
    own = dict(lm.named_parameters())
    missing = [n for n, p in own.items() if p.requires_grad and n not in state]
    extra = [n for n in state if n not in own]
    if missing or extra:
        raise RuntimeError(f"checkpoint does not match the model: missing {missing[:3]}, unexpected {extra[:3]}")
    with torch.no_grad():
        for n, v in state.items():
            own[n].copy_(v.to(own[n].device, own[n].dtype))


@contextlib.contextmanager
def inference_dtype(lm):
    """Inside this block the trained weights are bf16, like the frozen ones and like the exported file, so the
    library's streaming generation runs exactly as it will at inference. The float32 values come back after."""
    saved = [(p, p.data) for p in lm.parameters() if p.requires_grad]
    for p, data in saved:
        p.data = data.to(torch.bfloat16)
    try:
        yield
    finally:
        for p, data in saved:
            p.data = data


# ---------------------------------------------------------------- loss

def forward(lm, codes):
    """codes [B, 33, T] long. Returns the library's LMOutput (logits for the 16 English codebooks and the text)."""
    # the config declares a (empty) conditioner set: the library then wants a (empty) dict of condition tensors
    conditions = {} if lm.fuser is not None else None
    with torch.autocast(codes.device.type, dtype=torch.bfloat16):
        return lm(codes, condition_tensors=conditions)


def losses(lm, codes, text_pad_weight=0.5, semantic_weight=100.0):
    """The supervised loss of moshi-finetune, for our streams:
        text: cross-entropy, PAD targets weighted text_pad_weight
        audio: cross-entropy over the 16 English codebooks, the first (semantic) one weighted semantic_weight
       each a weighted mean; loss = text + audio. The Hindi rows are input only.
    Returns (loss, {parts for the log})."""
    out = forward(lm, codes)
    text_target, audio_target = codes[:, :1], codes[:, 1:1 + S.N_OUT]
    tm = out.text_mask
    ce_t = F.cross_entropy(out.text_logits[tm].float(), text_target[tm], reduction="none")
    w_t = torch.where(text_target[tm] == S.PAD, text_pad_weight, 1.0)
    text_loss = (ce_t * w_t).sum() / w_t.sum()

    am = out.mask
    ce_a = F.cross_entropy(out.logits[am].float(), audio_target[am], reduction="none")
    level = torch.arange(S.N_OUT, device=codes.device)[None, :, None].expand_as(am)[am]
    w_a = torch.where(level == 0, semantic_weight, 1.0)
    audio_loss = (ce_a * w_a).sum() / w_a.sum()

    with torch.no_grad():
        is_pad = text_target[tm] == S.PAD
        parts = {"loss": (text_loss + audio_loss).item(), "text": text_loss.item(), "audio": audio_loss.item(),
                 "text_words": ce_t[~is_pad].mean().item() if (~is_pad).any() else 0.0,
                 "text_pad": ce_t[is_pad].mean().item() if is_pad.any() else 0.0,
                 "semantic": ce_a[level == 0].mean().item(), "acoustic": ce_a[level > 0].mean().item()}
    return text_loss + audio_loss, parts


def token_logprobs(lm, codes):
    """Log-probability the model gives to every English-side token of codes (teacher-forced).
    Returns (logp [B, 17, T] with the text in row 0, mask [B, 17, T])."""
    out = forward(lm, codes)
    target = codes[:, :1 + S.N_OUT]
    mask = torch.cat([out.text_mask, out.mask], dim=1)
    safe = torch.where(mask, target, torch.zeros_like(target))
    lp_text = torch.log_softmax(torch.nan_to_num(out.text_logits.float()), -1).gather(-1, safe[:, :1, :, None])[..., 0]
    lp_audio = torch.log_softmax(torch.nan_to_num(out.logits.float()), -1).gather(-1, safe[:, 1:, :, None])[..., 0]
    return torch.cat([lp_text, lp_audio], dim=1), mask


# ---------------------------------------------------------------- export

_ATTN = None


def _file_name(name):
    """Model tensor name -> (the checkpoint file's name, index of the part or None). The file stores each
    attention block's projections fused: in_projs.0..N -> in_proj_weight, out_projs.0..N -> out_proj.weight (the
    library splits them on load)."""
    global _ATTN
    import re
    _ATTN = _ATTN or re.compile(r"(.*self_attn\.)(in|out)_projs\.(\d+)\.weight$")
    m = _ATTN.match(name)
    if m:
        return m.group(1) + ("in_proj_weight" if m.group(2) == "in" else "out_proj.weight"), int(m.group(3))
    return name, None


def _trained_tensors(lm, everything=False):
    """(model tensor name, tensor) for every trained weight, one at a time: a LoRA layer comes merged,
    W + scaling x B.A. With everything=True the untrained weights are included too (toy model: no base file)."""
    from moshi.modules.lora import LoRALinear
    for name, m in lm.named_modules():
        if isinstance(m, LoRALinear):
            yield f"{name}.weight", (m.frozen_W.weight.detach().float()
                                     + m.scaling * (m.lora_B.weight.detach().float() @ m.lora_A.weight.detach().float()))
    for n, p in lm.named_parameters():
        if ".lora_A." in n or ".lora_B." in n or ".frozen_W." in n:
            continue
        if p.requires_grad or everything:
            yield n, p.detach()


def _fuse(parts, key):
    return torch.cat([parts[key][i] for i in range(len(parts[key]))], dim=0)


def export(lm, out_path, base_weights=None, toy=False):
    """Write a full checkpoint in the base file's layout from the current (trained) model. Only tensors that
    hold trained weights are replaced; every other tensor is the base file's own. Layers are merged one at a
    time and moved to the CPU in the file's precision, so this needs no extra GPU memory."""
    if toy:                                               # no base file: the toy model's own weights stand in
        out, parts = {}, {}
        for name, w in _trained_tensors(lm, everything=True):
            key, i = _file_name(name)
            if i is None:
                out[key] = w.to(torch.bfloat16).cpu()
            else:
                parts.setdefault(key, {})[i] = w.to(torch.bfloat16).cpu()
        for key in parts:
            out[key] = _fuse(parts, key)
    else:
        out = load_file(str(base_weights or S.BASE_WEIGHTS))
    touched, parts = set(), {}
    for name, w in _trained_tensors(lm):
        key, i = _file_name(name)
        if key not in out:
            raise RuntimeError(f"trained tensor {name} has no place in the checkpoint file")
        w = w.to(out[key].dtype).cpu()
        if i is None:
            if w.shape != out[key].shape:
                raise RuntimeError(f"{key}: shape {tuple(w.shape)} does not match the file's {tuple(out[key].shape)}")
            out[key] = w
        else:
            parts.setdefault(key, {})[i] = w
        touched.add(key)
    for key in parts:
        fused = _fuse(parts, key)
        if fused.shape != out[key].shape:                 # e.g. only some projections of a block were trained
            raise RuntimeError(f"{key}: trained parts give shape {tuple(fused.shape)}, the file has {tuple(out[key].shape)}")
        out[key] = fused
    os.makedirs(os.path.dirname(str(out_path)) or ".", exist_ok=True)
    save_file(out, str(out_path), metadata={"format": "pt"})
    return {"tensors": len(out), "changed": len(touched), "path": str(out_path)}
