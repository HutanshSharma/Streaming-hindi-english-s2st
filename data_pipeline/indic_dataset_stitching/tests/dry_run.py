"""Reports what the build would produce from the current plan and gate results, without rendering anything.
Uses the build's own rules and selection order. Run with ENGINE_TEST=1 for the test sample."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np

import build as B
import config as C

pools, dup, rejects, breaks, clip_rejects, _ = B.candidates(os.path.join(C.ARCHIVE, C.BATCH))
total, rows = 0.0, []
for cat in B.ORDER:
    want = (C.TARGET_SOURCE_H * 3600 - total) if cat == "general" else C.QUOTA_H.get(cat, 0) * 3600
    secs = [B.source_seconds(s) for s in pools[cat]]
    got, used = 0.0, []
    for s, spec in zip(secs, pools[cat]):
        if got >= want:
            break
        got += s
        used.append((s, len(spec.get("chunks", [])) - 1))
    if cat != "no_speech":
        total += got
    rows.append((cat, sum(secs) / 3600, want / 3600, got / 3600, used))
print(f"{'category':15s} {'available':>9s} {'wanted':>7s} {'used':>7s} {'clips':>6s} {'median':>7s} | share of used audio by clip length: <20 s, 20-40 s, 40-60 s | joins/min")
all_used = []
for cat, have, want, got, used in rows:
    all_used += used
    if not used:
        print(f"{cat:15s} {have:9.2f} {want:7.2f} {got:7.2f}      0")
        continue
    s = np.array([u[0] for u in used])
    j = sum(u[1] for u in used)
    bands = [s[(s >= a) & (s < b)].sum() / s.sum() for a, b in ((0, 20), (20, 40), (40, 61))]
    print(f"{cat:15s} {have:9.2f} {want:7.2f} {got:7.2f} {len(s):6d} {np.median(s):6.1f}s | {bands[0]:5.1%} {bands[1]:5.1%} {bands[2]:5.1%} | {j / (s.sum() / 60):5.1f}")
s = np.array([u[0] for u in all_used])
bands = [s[(s >= a) & (s < b)].sum() / s.sum() for a, b in ((0, 20), (20, 40), (40, 61))]
print(f"TOTAL hours towards the target {total / 3600:.2f} of {C.TARGET_SOURCE_H:g} | all clips {len(s)}, median {np.median(s):.1f} s | by length {bands[0]:.1%} {bands[1]:.1%} {bands[2]:.1%}")
print("chunk rejects", dict(sorted(rejects.items(), key=lambda kv: -kv[1])))
print("joins refused", dict(sorted(breaks.items(), key=lambda kv: -kv[1])))
print("clip rejects", dict(clip_rejects), "| duplicate chunks", dup)
