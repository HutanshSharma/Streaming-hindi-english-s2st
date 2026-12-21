"""Checks that need no speech recognition: dev loss, generation, and scores read off the text stream.

generate() runs the model exactly as inference does (the library's LMGen, warm-up frames, input EOS, sampling
with temperature and top-k) for a batch of Hindi inputs and returns the tokens it produced. The same function
makes the GRPO rollouts.

quick_scores() are for choosing between runs quickly; they are NOT the reported scores. They read the model's
text stream (what it intends to say), not its audio: BLEU against the reference text, and when each word was
written. The reported before/after numbers come from ../run_model.py + ../score_test.py on the exported
weights (speech recognition on the audio).
"""
import contextlib
import math
import re
import statistics
from collections import Counter

import torch

from finetuner_initial import settings as S
from finetuner_initial.common import model as M
from finetuner_initial.common import pairs as P

_tok = None


def tokenizer():
    global _tok
    if _tok is None:
        _tok = P.load_tokenizer()
    return _tok


# ---------------------------------------------------------------- BLEU (training-time monitor and reward)

def words(text):
    return re.sub(r"[^a-z0-9' ]+", " ", text.lower().replace("-", " ")).split()


def _stats(hyp, ref):
    out = []
    for n in range(1, 5):
        h = Counter(tuple(hyp[i:i + n]) for i in range(len(hyp) - n + 1))
        r = Counter(tuple(ref[i:i + n]) for i in range(len(ref) - n + 1))
        out.append((sum(min(c, r[g]) for g, c in h.items()), max(len(hyp) - n + 1, 0)))
    return out


def _bleu(stats, hyp_len, ref_len, smooth):
    if hyp_len == 0 or ref_len == 0:
        return 0.0
    logs = []
    for n, (match, total) in enumerate(stats):
        if smooth and n > 0:
            match, total = match + 1, total + 1               # add-one smoothing for 2- to 4-grams
        if match == 0 or total == 0:
            return 0.0
        logs.append(math.log(match / total))
    bp = 1.0 if hyp_len >= ref_len else math.exp(1 - ref_len / hyp_len)
    return 100.0 * bp * math.exp(sum(logs) / 4)


def sentence_bleu(hyp, ref):
    """BLEU-4 of two word lists, 0..100, add-one smoothed (so a short prefix still gets a graded score)."""
    return _bleu(_stats(hyp, ref), len(hyp), len(ref), smooth=True)


def corpus_bleu(hyps, refs):
    total = [[0, 0] for _ in range(4)]
    for h, r in zip(hyps, refs):
        for n, (m, t) in enumerate(_stats(h, r)):
            total[n][0] += m
            total[n][1] += t
    return _bleu(total, sum(map(len, hyps)), sum(map(len, refs)), smooth=False)


# ---------------------------------------------------------------- dev loss

@torch.no_grad()
def dev_loss(lm, dev_set, device, text_pad_weight=0.5, semantic_weight=100.0, batch_size=8):
    lm.eval()
    order = sorted(range(len(dev_set)), key=lambda i: dev_set.items[i]["frames"])
    total, n = {}, 0
    for a in range(0, len(order), batch_size):
        idx = order[a:a + batch_size]
        codes = P.collate([dev_set.grid(i) for i in idx]).to(device)
        loss, parts = M.losses(lm, codes, text_pad_weight, semantic_weight)
        parts["loss"] = loss.item()
        for k, v in parts.items():
            total[k] = total.get(k, 0.0) + v * len(idx)
        n += len(idx)
    return {f"dev_{k}": round(v / n, 4) for k, v in total.items()}


# ---------------------------------------------------------------- generation

@torch.no_grad()
def generate(lm, pair_set, items, device, copies=1, temp=0.8, top_k=250, seed=None, greedy=False):
    """Run the model on the Hindi of each item, `copies` times each (item 0's copies first).
    Returns a list of dicts: {"item", "text" [F] long, "audio" [16, F] long, "frames", "ended"}; frames includes
    the text EOS frame when the model ended by itself (ended=True), else it is the cap."""
    import numpy as np
    from moshi.models import LMGen
    lm.eval()
    if seed is not None:
        torch.manual_seed(seed)
    owners = [it for it in items for _ in range(copies)]
    hindi = []
    for it in items:
        h = np.load(S.CODES / it["hindi_codes"]).astype(np.int64)
        h[:, min(it["input_end"], h.shape[1] - 1)] = S.INPUT_EOS
        hindi += [torch.from_numpy(h)] * copies
    B = len(owners)
    ends = torch.tensor([it["input_end"] for it in owners])
    caps = torch.tensor([h.shape[1] for h in hindi])           # input_end + TAIL_FRAMES
    warm = torch.from_numpy(pair_set.warmup).to(device)        # [16, 2]
    from moshi.run_inference import get_condition_tensors
    text, audio = [], []
    done_at = torch.full((B,), -1)
    with contextlib.ExitStack() as stack:
        stack.enter_context(M.inference_dtype(lm))             # all weights bf16, as in the exported model
        gen = LMGen(lm, use_sampling=not greedy, temp=temp, temp_text=temp, top_k=top_k, top_k_text=top_k,
                    condition_tensors=get_condition_tensors("hibiki", lm, B, 1.0))
        stack.enter_context(gen.streaming(B))
        for k in range(2):
            gen.step(warm[None, :, k:k + 1].expand(B, -1, -1).contiguous())
        for s in range(int(caps.max())):
            frame = torch.stack([h[:, min(s, h.shape[1] - 1)] for h in hindi]).to(device)[:, :, None]
            out = gen.step(frame)
            assert out is not None
            t = out[:, 0, 0].cpu()
            text.append(t)
            audio.append(out[:, 1:, 0].cpu())
            newly = (done_at < 0) & (((t == S.EOS) & (s > ends)) | (s >= caps - 1))
            done_at[newly] = s
            if (done_at >= 0).all():
                break
    text, audio = torch.stack(text, 1), torch.stack(audio, 2)
    results = []
    for b, it in enumerate(owners):
        f = int(done_at[b]) + 1
        results.append({"item": it, "text": text[b, :f].clone(), "audio": audio[b, :, :f].clone(), "frames": f,
                        "ended": bool(text[b, f - 1] == S.EOS)})
    return results


def rollout_grid(pair_set, r):
    """The [33, F] grid of a generated sequence: its own text and audio, and the Hindi it heard."""
    hi = torch.from_numpy(pair_set.hindi_row(r["item"], r["frames"]))
    return torch.cat([r["text"][None], r["audio"], hi], dim=0)


def hypothesis(text_tokens):
    """(decoded text, [frame of each word's first token])."""
    tok = tokenizer()
    ids = [int(v) for v in text_tokens if int(v) > 3]
    starts = [k for k, v in enumerate(text_tokens.tolist()) if v > 3 and tok.id_to_piece(v).startswith("▁")]
    return tok.decode(ids), starts


def text_laal(times, source_end):
    """Average lag of the words against a speaker-paced ideal (same formula as ../score_test.py)."""
    n = len(times)
    if n == 0:
        return None
    rate, lags, prev = n / source_end, [], -9.0
    for i, t in enumerate(times):
        c = max(t, prev + 1 / rate) if i else t
        prev = c
        lags.append(c - i / rate)
    return sum(lags) / n


def quick_scores(lm, dev_set, n, device, seed=0, batch_size=16, temp=0.8, top_k=250):
    items = dev_set.items[:n]
    hyps, refs, laal, first, end_off, ended = [], [], [], [], [], 0
    for a in range(0, len(items), batch_size):
        for r in generate(lm, dev_set, items[a:a + batch_size], device, seed=seed + a, temp=temp, top_k=top_k):
            it = r["item"]
            hyp, starts = hypothesis(r["text"])
            hyps.append(words(hyp))
            refs.append(words(" ".join(s["target_text"] for s in it["sentences"])))
            times = [k / S.FPS for k in starts]
            if times:
                laal.append(text_laal(times, it["hi_word_ends"][-1]))
                first.append(times[0] - it["sentences"][0]["hi_start"])
            end_off.append((r["frames"] - 1 - it["input_end"]) / S.FPS)
            ended += r["ended"]
    med = lambda x: round(statistics.median(x), 2) if x else None     # noqa: E731
    return {"gen_pairs": len(items), "text_bleu": round(corpus_bleu(hyps, refs), 2), "text_laal": med(laal),
            "first_word_lag": med(first), "end_offset": med(end_off),
            "words_vs_reference": round(sum(map(len, hyps)) / max(1, sum(map(len, refs))), 3),
            "ended_by_itself": round(ended / max(1, len(items)), 3)}
