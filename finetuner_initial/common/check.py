"""The format check: do our pairs look like what the base model already knows? Run it before any training.

Every convention of the pair builder is tested by shifting one thing and watching the base model's surprise
(its teacher-forced loss). The convention is right when the loss is lowest at shift 0.

1. Self-pairs. The base model translates a few dev clips; its own text and audio tokens with the Hindi it
   heard are, by definition, pairs in its own conventions. Rebuilding the Hindi rows with our builder and
   shifting them by -1 .. +2 frames must give the lowest loss at 0: that tests the Hindi alignment
   (HINDI_SHIFT), the warm-up frame and the input EOS position.
2. Bulbul pairs of the same clips. Shifting our text stream by -2 .. +2 frames against the English audio must
   give the lowest semantic (first audio codebook) loss at 0: that tests where the pair builder puts the words.
   The same shift on the self-pairs is the control: there the right answer is 0 by definition. It shows the
   semantic loss has a sharp minimum at the true alignment, while the text-word loss hardly rises when the
   text comes one frame late (the audio has already given the word away), so only the semantic loss is used.
3. L_self against L_bulbul: the Bulbul pairs should be more surprising than the model's own outputs, but of
   the same order. A huge gap on one stream points at a bug in that stream.
"""
import json

import torch

from finetuner_initial import settings as S
from finetuner_initial.common import model as M
from finetuner_initial.common import pairs as P
from finetuner_initial.common.evaluate import generate


def _loss(lm, grids, device, batch=4):
    total, n = {}, 0
    for a in range(0, len(grids), batch):
        chunk = grids[a:a + batch]
        _, parts = M.losses(lm, P.collate(chunk).to(device))
        for k, v in parts.items():
            total[k] = total.get(k, 0.0) + v * len(chunk)
        n += len(chunk)
    return {k: round(v / n, 3) for k, v in total.items()}


def _shift_text(grid, k):
    g = grid.clone()
    text = torch.full_like(g[0], S.PAD)
    if k >= 0:
        text[k:] = g[0][: g.shape[1] - k]
    else:
        text[:k] = g[0][-k:]
    g[0] = text
    return g


@torch.no_grad()
def run(variant, n=8, device="cuda", toy=False, lm=None, out=None, batch=4):
    dev = P.Pairs(variant, "dev", exclude=["garbled"])
    order = sorted(range(len(dev)), key=lambda i: dev.items[i]["frames"])[:n]      # the shortest: fast and light
    items = [dev.items[i] for i in order]
    lm = lm or M.load_lm(device=device, toy=toy)
    report = {"variant": variant, "pairs": len(items)}

    rolls = []
    for a in range(0, len(items), batch):
        rolls += generate(lm, dev, items[a:a + batch], device, seed=0)
    hindi_shift = {}
    for k in (-1, 0, 1, 2):
        grids = []
        for r in rolls:
            hi = torch.from_numpy(dev.hindi_row(r["item"], r["frames"], shift=S.HINDI_SHIFT + k))
            grids.append(torch.cat([r["text"][None], r["audio"], hi], dim=0))
        hindi_shift[k] = _loss(lm, grids, device, batch)
    report["self_pairs_hindi_shift"] = hindi_shift
    # control for test 2: the model's own text against its own audio is right at 0 by definition, so whatever
    # this shows away from 0 is the test's own bias (later text is easier to predict: the audio has started)
    self_grids = [torch.cat([r["text"][None], r["audio"], torch.from_numpy(dev.hindi_row(r["item"], r["frames"]))], dim=0)
                  for r in rolls]
    report["self_pairs_text_shift"] = {k: _loss(lm, [_shift_text(g, k) for g in self_grids], device, batch)
                                       for k in (-2, -1, 0, 1, 2)}

    bulbul = [dev.grid(i) for i in order]
    report["bulbul_pairs_text_shift"] = {k: _loss(lm, [_shift_text(g, k) for g in bulbul], device, batch) for k in (-2, -1, 0, 1, 2)}
    report["L_self"], report["L_bulbul"] = hindi_shift[0], report["bulbul_pairs_text_shift"][0]

    best_hi = min(hindi_shift, key=lambda k: hindi_shift[k]["text"] + hindi_shift[k]["semantic"])
    # judged on the semantic (first audio codebook) loss only: the control shows it has a sharp minimum at the
    # true alignment, while the text-word loss barely rises when the text comes late (the audio gives the word away)
    best_tx = min(report["bulbul_pairs_text_shift"], key=lambda k: report["bulbul_pairs_text_shift"][k]["semantic"])
    best_ctl = min(report["self_pairs_text_shift"], key=lambda k: report["self_pairs_text_shift"][k]["semantic"])
    report["control_ok"] = best_ctl == 0
    report["hindi_alignment_ok"], report["text_placement_ok"] = best_hi == 0, best_tx == 0

    print("\n1. Self-pairs, Hindi rows shifted (lowest text + semantic loss should be at 0)")
    for k, v in hindi_shift.items():
        print(f"   shift {k:+d}: text {v['text']:.3f}  text words {v['text_words']:.3f}  semantic {v['semantic']:.3f}  "
              f"acoustic {v['acoustic']:.3f}{'   <- lowest' if k == best_hi else ''}")
    print("2. Bulbul pairs, text stream shifted (lowest SEMANTIC loss should be at 0; the text-word loss is")
    print("   shown for information: it is biased towards later text, see the control)")
    for k, v in report["bulbul_pairs_text_shift"].items():
        print(f"   shift {k:+d}: text words {v['text_words']:.3f}  semantic {v['semantic']:.3f}{'   <- lowest semantic' if k == best_tx else ''}")
    print("   control: the same shift on the model's own outputs (right at 0 by definition)")
    for k, v in report["self_pairs_text_shift"].items():
        print(f"   shift {k:+d}: text words {v['text_words']:.3f}  semantic {v['semantic']:.3f}{'   <- lowest semantic' if k == best_ctl else ''}")
    if not report["control_ok"]:
        print("   the control itself is not at 0: the test cannot be trusted on these clips, use more pairs")
    print(f"3. L_self   text {report['L_self']['text']:.3f}  semantic {report['L_self']['semantic']:.3f}  acoustic {report['L_self']['acoustic']:.3f}")
    print(f"   L_bulbul text {report['L_bulbul']['text']:.3f}  semantic {report['L_bulbul']['semantic']:.3f}  acoustic {report['L_bulbul']['acoustic']:.3f}")
    print(f"Hindi alignment: {'OK' if report['hindi_alignment_ok'] else 'NOT at 0 - fix HINDI_SHIFT before training'}; "
          f"text placement: {'OK' if report['text_placement_ok'] else 'NOT at 0 - fix the text stream builder before training'}")
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=1)
    return report
