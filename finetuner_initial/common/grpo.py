"""GRPO: reinforcement learning on the model's own translations, after supervised fine-tuning.

Follows Hibiki-Zero (arXiv 2602.11072, sections 3.3 and 4.2.5), with its numbers as defaults:

1. Rollouts. For each Hindi input, the "old" policy (a copy of the trained weights, refreshed every `tau`
   updates) generates `group` translations, sampled as at inference (temperature 0.8, top-k 250).
2. Process reward, read off the text stream (no speech recognition). At the end of every `n_words`-th Hindi
   word, at frame t:
        r_t = (1 - alpha) x BLEU(what the model has written by t, the reference of the sentences finished by t)
              + alpha x BLEU(its whole translation, the whole reference)
   A translation that is already there when a Hindi sentence ends scores higher than a late one, so a LOW
   alpha pushes latency down and a HIGH alpha protects quality: alpha is the latency knob.
3. Advantage. Each reward is normalised inside its group (minus the mean, divided by the standard deviation,
   per reward index); a token's advantage is the sum of the normalised rewards from its frame on.
4. Update. PPO's clipped objective on the probability ratio new / old of every generated token (text and the
   16 English codebooks), clip 0.2, the text stream weighted `text_weight` (100) against 1 per codebook, no KL
   term.

Three additions to the paper, all marked in the code: a last reward at the end of every rollout (its whole-
translation BLEU), so the words spoken after the last Hindi word also get a signal; an optional entity
term in the whole-translation score (`entity_weight`, 0 = off, the paper's reward); and an optional wider
reference for the prefix score (`prefix_reference`: "finished" = only the sentences finished by t, the reward
described above and the default; "share" = those sentences plus the same share of the running sentence's
English words as of its Hindi words heard by t). With "finished", words already written for the running
sentence count as wrong, so writing earlier is hardly rewarded; "share" rewards it.

GRPO learns from scores, not from audio targets, so no Bulbul audio is involved here; the only data is the
Hindi audio and the reference English text of our own records.
"""
import json
import math
import os
import random
import time

import torch
from safetensors.torch import load_file

from finetuner_initial import settings as S
from finetuner_initial.common import model as M
from finetuner_initial.common import pairs as P
from finetuner_initial.common import sft
from finetuner_initial.common.evaluate import (generate, quick_scores, rollout_grid, sentence_bleu, text_laal,
                                               tokenizer, words)

NUMBER = set("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
             "seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety hundred thousand lakh "
             "lakhs crore crores double triple half quarter percent".split())


def entity_words(text):
    """Names (capitalised, not first in a sentence), number words and acronyms of a reference text."""
    import re
    out = []
    for sent in re.split(r"(?<=[.?!;:])\s+", text):
        for i, w in enumerate(sent.split()):
            for part in w.strip(".,?!;:\"'()").replace("-", " ").split():
                if part.lower() in NUMBER or (part.isupper() and len(part) >= 2) or (i > 0 and part[:1].isupper()
                                                                                     and part not in ("I", "I'm", "I've", "I'll", "I'd")):
                    out += words(part)
    return out


def entity_recall(hyp_words, ref_entities):
    if not ref_entities:
        return None
    from collections import Counter
    h, r = Counter(hyp_words), Counter(ref_entities)
    return sum(min(n, h[k]) for k, n in r.items()) / len(ref_entities)


def reward_frames(item, n_words):
    """Grid frames at the end of every n_words-th Hindi word, plus the last Hindi word."""
    ends = item["hi_word_ends"]
    picked = ends[n_words - 1::n_words]
    if not picked or picked[-1] != ends[-1]:
        picked = picked + [ends[-1]]
    return [math.ceil(e * S.FPS) + S.HINDI_SHIFT for e in picked]


def prefix_reference_words(item, t, mode="finished"):
    """The reference words for the prefix score at grid frame t (see the top of this file)."""
    heard = lambda seconds: math.ceil(seconds * S.FPS) + S.HINDI_SHIFT <= t      # noqa: E731
    ref, sentences = [], item["sentences"]
    for k, s in enumerate(sentences):
        if heard(s["hi_end"]):
            ref += words(s["target_text"])
            continue
        if mode == "share":                                       # addition to the paper (see top)
            after = sentences[k - 1]["hi_end"] if k else -1.0
            inside = [e for e in item["hi_word_ends"] if after < e <= s["hi_end"] + 0.02]
            done = sum(1 for e in inside if heard(e))
            if done:
                english = words(s["target_text"])
                ref += english[:len(english) * done // len(inside)]
        break
    return ref


def rewards(r, alpha, n_words, entity_weight=0.0, prefix_reference="finished"):
    """One rollout -> ([frame of each reward], [reward], whole-translation BLEU)."""
    tok, item = tokenizer(), r["item"]
    text = r["text"].tolist()
    said = [(k, v) for k, v in enumerate(text) if v > 3]
    ref_full = words(" ".join(s["target_text"] for s in item["sentences"]))
    hyp_full = words(tok.decode([v for _, v in said]))
    full = sentence_bleu(hyp_full, ref_full)
    if entity_weight:                                             # addition to the paper (see top)
        rec = entity_recall(hyp_full, entity_words(" ".join(s["target_text"] for s in item["sentences"])))
        if rec is not None:
            full = (1 - entity_weight) * full + entity_weight * 100.0 * rec
    frames, values = [], []
    for t in reward_frames(item, n_words):
        if t >= r["frames"]:
            break
        ref = prefix_reference_words(item, t, prefix_reference)
        partial = sentence_bleu(words(tok.decode([v for k, v in said if k <= t])), ref) if ref else 0.0
        frames.append(t)
        values.append((1 - alpha) * partial + alpha * full)
    frames.append(r["frames"] - 1)                                # addition to the paper: a last reward at the end
    values.append(full)
    return frames, values, full


def advantages(group, alpha, n_words, entity_weight, prefix_reference="finished"):
    """The rollouts of one input -> per-frame advantage [F] for each, and their whole-translation BLEUs."""
    scored = [rewards(r, alpha, n_words, entity_weight, prefix_reference) for r in group]
    n = max(len(v) for _, v, _ in scored)
    adv = [torch.zeros(r["frames"]) for r in group]
    for j in range(n):
        # index from the end for the last reward, so every rollout's final reward is compared with the others'
        last = j == n - 1
        idx = [(len(v) - 1 if last else j) for _, v, _ in scored]
        have = [g for g, (_, v, _) in enumerate(scored) if (last or j < len(v) - 1)]
        if len(have) < 2:
            continue
        vals = torch.tensor([scored[g][1][idx[g]] for g in have])
        std = vals.std(unbiased=False)
        if std < 1e-6:
            continue
        norm = (vals - vals.mean()) / std
        for g, z in zip(have, norm):
            adv[g][: scored[g][0][idx[g]] + 1] += z             # every token up to that reward's frame
    return adv, [full for _, _, full in scored]


def train(cfg, run_dir, device="cuda", toy=False, lm=None, params=None):
    """cfg: see run_full/config.json ("grpo"). cfg["init"] is the SFT checkpoint to start from (a
    ckpt/step_N.safetensors of a run with the same method and LoRA settings), or null for the base model."""
    os.makedirs(run_dir, exist_ok=True)
    torch.manual_seed(cfg["seed"])
    rng = random.Random(cfg["seed"])
    train_set = P.Pairs(cfg["variant"], "train", exclude=cfg.get("exclude", ["garbled", "text_in_heldout"]),
                        limit=cfg.get("limit_train"), seed=cfg["seed"])
    dev_set = P.Pairs(cfg["variant"], "dev", exclude=["garbled"], limit=cfg.get("dev_pairs", 64), seed=0)
    if lm is None:
        lm, params = sft.build(cfg, device, toy)
        if cfg.get("init"):
            M.load_trainable(lm, load_file(cfg["init"]))
    opt = torch.optim.AdamW(params, lr=cfg["lr"], betas=(0.9, 0.95), weight_decay=cfg["weight_decay"])

    update = 0
    if os.path.exists(f"{run_dir}/ckpt/state.pt"):
        state = torch.load(f"{run_dir}/ckpt/state.pt", map_location="cpu")
        update = state["step"]
        M.load_trainable(lm, load_file(f"{run_dir}/ckpt/step_{update}.safetensors"))
        opt.load_state_dict(state["optimizer"])
        rng.setstate(tuple(map(lambda x: tuple(x) if isinstance(x, list) else x, state["rng"])))
        print(f"resumed from update {update}", flush=True)
    else:
        with open(f"{run_dir}/run.json", "w", encoding="utf-8") as f:
            json.dump({"stage": "grpo", "config": cfg, "train_inputs": len(train_set),
                       "trained_parameters": sum(p.numel() for p in params),
                       "reward": "(1 - alpha) x BLEU(prefix, reference of the prefix) + alpha x BLEU(whole), on the text "
                                 "stream, every n_words Hindi words, plus a last reward at the end; the reference "
                                 "of the prefix is " + ("the finished sentences plus the heard share of the running one"
                                                        if cfg.get("prefix_reference", "finished") == "share"
                                                        else "the finished sentences"),
                       "base_weights": "toy model" if toy else str(S.BASE_WEIGHTS), "torch": torch.__version__,
                       "gpu": torch.cuda.get_device_name(0) if device == "cuda" else "cpu"}, f, indent=1)
    print(f"grpo: {len(train_set)} inputs, updates {update} -> {cfg['updates']}, alpha {cfg['alpha']}", flush=True)

    old = [p.detach().clone() for p in params]
    while update < cfg["updates"]:
        t0 = time.time()
        if update % cfg["tau"] == 0:                              # refresh the old policy
            old = [p.detach().clone() for p in params]
        items = [train_set.items[i] for i in rng.sample(range(len(train_set)), cfg["inputs_per_update"])]

        # 1. rollouts and their old log-probabilities, under the old policy
        current = [p.detach().clone() for p in params]
        with torch.no_grad():
            for p, o in zip(params, old):
                p.copy_(o)
        rolls = generate(lm, train_set, items, device, copies=cfg["group"], temp=cfg["temperature"],
                         top_k=cfg["top_k"], seed=cfg["seed"] * 100003 + update)
        order = sorted(range(len(rolls)), key=lambda b: rolls[b]["frames"])
        micro = [order[a:a + cfg["micro_batch"]] for a in range(0, len(order), cfg["micro_batch"])]
        grids, old_lp = {}, {}
        with torch.no_grad():
            for m, idx in enumerate(micro):
                grids[m] = P.collate([rollout_grid(train_set, rolls[b]) for b in idx])
                old_lp[m] = M.token_logprobs(lm, grids[m].to(device))[0].cpu()
            for p, c in zip(params, current):
                p.copy_(c)
        del current

        # 2. rewards and advantages, group by group
        adv, bleus = [None] * len(rolls), []
        for g in range(len(items)):
            members = list(range(g * cfg["group"], (g + 1) * cfg["group"]))
            a, full = advantages([rolls[b] for b in members], cfg["alpha"], cfg["n_words"], cfg.get("entity_weight", 0.0),
                                 cfg.get("prefix_reference", "finished"))
            for b, x in zip(members, a):
                adv[b] = x
            bleus += full

        # 3. the clipped policy update
        lm.train()
        opt.zero_grad(set_to_none=True)
        weight = torch.ones(1 + S.N_OUT, device=device)
        weight[0] = cfg["text_weight"]
        total, clipped, n_tok = 0.0, 0.0, 0
        for m, idx in enumerate(micro):
            codes = grids[m].to(device)
            A = torch.zeros(len(idx), codes.shape[2], device=device)
            for row, b in enumerate(idx):
                A[row, : rolls[b]["frames"]] = adv[b].to(device)
            lp, mask = M.token_logprobs(lm, codes)
            ratio = torch.exp(lp - old_lp[m].to(device))
            gain = torch.minimum(ratio * A[:, None], ratio.clamp(1 - cfg["clip"], 1 + cfg["clip"]) * A[:, None])
            per_stream = -(gain * mask).sum(dim=(0, 2)) / mask.sum(dim=(0, 2)).clamp(min=1)
            loss = (per_stream * weight).sum() / weight.sum() * len(idx) / len(rolls)
            loss.backward()
            total += loss.item()
            with torch.no_grad():
                clipped += float((((ratio - 1).abs() > cfg["clip"]) & mask).sum())
                n_tok += int(mask.sum())
        grad_norm = float(torch.nn.utils.clip_grad_norm_(params, cfg["clip_grad"]))
        if not math.isfinite(grad_norm):
            raise RuntimeError(f"gradient is not finite at update {update}: lower the learning rate")
        opt.step()
        lm.eval()
        update += 1

        laal = []
        for r in rolls:
            starts = [k for k, v in enumerate(r["text"].tolist()) if v > 3 and tokenizer().id_to_piece(v).startswith("▁")]
            if starts:
                laal.append(text_laal([k / S.FPS for k in starts], r["item"]["hi_word_ends"][-1]))
        row = {"update": update, "loss": round(total, 5), "rollout_bleu": round(sum(bleus) / len(bleus), 2),
               "rollout_text_laal": round(sum(laal) / max(1, len(laal)), 2),
               "rollout_end_offset": round(sum((r["frames"] - 1 - r["item"]["input_end"]) / S.FPS for r in rolls) / len(rolls), 2),
               "ended_by_itself": round(sum(r["ended"] for r in rolls) / len(rolls), 3),
               "clipped_share": round(clipped / max(1, n_tok), 4), "grad_norm": round(grad_norm, 3),
               "seconds": round(time.time() - t0, 1),
               "gpu_gb": round(torch.cuda.max_memory_allocated() / 1e9, 1) if device == "cuda" else 0}
        with open(f"{run_dir}/log.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
        if update % cfg["eval_every"] == 0 or update == cfg["updates"]:
            ev = {"update": update, **quick_scores(lm, dev_set, cfg.get("generate_pairs", 32), device, seed=0)}
            with open(f"{run_dir}/eval.jsonl", "a") as f:
                f.write(json.dumps(ev) + "\n")
            print("dev", json.dumps(ev), flush=True)
        if update % cfg["ckpt_every"] == 0 or update == cfg["updates"]:
            sft.save_checkpoint(lm, run_dir, update, {"optimizer": opt.state_dict(), "rng": rng.getstate()}, cfg)
    return lm
