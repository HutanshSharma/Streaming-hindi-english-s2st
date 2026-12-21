"""Measures the one-speaker gate directly: slip a chunk from another speaker into a real stretch and count how often it is caught.
Also counts how often a genuine chunk is wrongly rejected. Usage: python tests/speaker_stitch_control.py [trials]
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np

import config as C
import gate as GT
import rules as R

trials = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
arch = os.path.join(C.ARCHIVE, C.BATCH)
plan = json.load(open(os.path.join(arch, "plan.json"), encoding="utf8"))
gate = {}
for line in open(os.path.join(arch, "gate.jsonl"), encoding="utf8"):
    r = json.loads(line)
    gate[r["path"]] = r
embs = GT.load_embeddings(os.path.join(C.WORK, "emb_" + C.BATCH))
parts = []
for run in plan["runs"]:
    if run["cat"] in ("unintelligible", "no_speech"):
        continue
    for part in R.parts_of_run(run, gate, speaker=False):
        ids = [c["path"] for c in part if c["path"] in embs]
        if len(ids) >= 3:
            parts.append((run["speaker"], run["cat"], ids))
rng = random.Random(C.SEED)
results = {t: dict(caught=0, false_reject=0) for t in (0.4, 0.45, 0.5, 0.55, 0.6)}
done = 0
for _ in range(trials):
    spk, cat, ids = rng.choice(parts)
    spk2, _, ids2 = rng.choice(parts)
    if spk == spk2:
        continue
    done += 1
    intruder = rng.choice(ids2)
    E = np.stack([embs[p][-1] for p in ids] + [embs[intruder][-1]])
    med = E[int(np.argmax((E @ E.T).sum(axis=1)))]
    sim = E @ med
    own, other = sim[:-1], float(sim[-1])
    for t, v in results.items():
        v["caught"] += other < t
        v["false_reject"] += float((own < t).sum()) / len(own)
print(f"{len(parts)} stretches of 3 or more chunks, {done} trials")
for t, v in results.items():
    print(f"threshold {t}: another speaker's chunk caught {v['caught'] / done:.2%}, genuine chunks wrongly rejected {v['false_reject'] / done:.2%}")
