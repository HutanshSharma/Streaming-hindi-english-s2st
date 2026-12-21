#!/bin/bash
# Run the GRPO weights again, with new random seeds, on every validation clip that had junk text in an earlier run.
set -o pipefail
exec > >(tee -a ~/training_logs/eval/score_junk.log) 2>&1
M=$HOME/models/hibiki-zero
OUT=/mnt/localssd/$USER/eval_runs
MAN=$HOME/pairdata/manifest.jsonl
VAL=/mnt/localssd/$USER/val
GRPO=/mnt/localssd/$USER/ft_work/runs/full_grpo/export/model.safetensors
CFG=$HOME/models/decode_cfg/config_t05k25.json
echo "=== junk clip test starts $(date)"
pgrep -u $USER -f "run_model.py|main.py run_full" > /dev/null && { echo "another model run is still going: stopped"; exit 1; }
for f in $GRPO $M/config.json $CFG $OUT/full_grpo3_A_val/outputs.jsonl; do
  [ -s "$f" ] || { echo "MISSING: $f"; exit 1; }
done
python - <<'PY' || { echo "could not list the junk clips: stopped"; exit 1; }
import json, os, re
out = "/mnt/localssd/%s/eval_runs/" % os.environ["USER"]
junk = re.compile(r"<\|[^|]*\|>|\ufffd|[^\x00-\x7f\u2018\u2019\u201c\u201d\u2014\u2013\u2026\u20b9]")
ids = set()
for d in ("full_grpo3_A_val", "grpo3_t05k50_val", "grpo3_t08k25_val", "grpo3_t05k25_val", "grpo3_t065k25_val"):
    p = out + d + "/outputs.jsonl"
    if not os.path.exists(p):
        print("not found, left out:", d); continue
    with open(p, encoding="utf-8") as f:
        bad = [r["id"] for r in map(json.loads, filter(str.strip, f)) if junk.search(r["text"])]
    print("%-20s %d junk clips" % (d, len(bad))); ids.update(bad)
with open(os.path.expanduser("~/junk_ids.txt"), "w") as f:
    f.write("\n".join(sorted(ids)) + "\n")
print("clips to run again:", len(ids))
PY
one() {   # name, config file, seed
  R=$OUT/$1
  echo "=== $1 starts $(date)"
  python ~/code/run_model.py --ids ~/junk_ids.txt --manifest $MAN --audio-root $VAL \
    --config-path $2 --tokenizer $M/tokenizer_spm_48k_multi6_2.model \
    --mimi-weight $M/mimi-pytorch-e351c8d8@125.safetensors --model-weight $GRPO --seed $3 --out $R || return 1
  mkdir -p ~/training_logs/eval/$1
  cp $R/outputs.jsonl $R/run_info.json ~/training_logs/eval/$1/
  echo "=== $1 done $(date)"
}
one junk_default_seed1 $M/config.json 1 || echo "FAILED: junk_default_seed1"
for s in 1 2 3; do one junk_t05k25_seed$s $CFG $s || echo "FAILED: junk_t05k25_seed$s"; done
python - <<'PY'
import json, os, re
out = "/mnt/localssd/%s/eval_runs/" % os.environ["USER"]
junk = re.compile(r"<\|[^|]*\|>|\ufffd|[^\x00-\x7f\u2018\u2019\u201c\u201d\u2014\u2013\u2026\u20b9]")
def load(d):
    p = out + d + "/outputs.jsonl"
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        return {r["id"]: r["text"] for r in map(json.loads, filter(str.strip, f))}
ids = open(os.path.expanduser("~/junk_ids.txt")).read().split()
old = [("def", "full_grpo3_A_val"), (".5k50", "grpo3_t05k50_val"), (".5k25", "grpo3_t05k25_val"), (".65k25", "grpo3_t065k25_val"), (".8k25", "grpo3_t08k25_val")]
new = [("def s1", "junk_default_seed1"), (".5k25 s1", "junk_t05k25_seed1"), (".5k25 s2", "junk_t05k25_seed2"), (".5k25 s3", "junk_t05k25_seed3")]
runs = [(n, load(d)) for n, d in old + new]
runs = [(n, t) for n, t in runs if t is not None]
mark = lambda t, i: "  -  " if i not in t else ("JUNK " if junk.search(t[i]) else "  .  ")
print("\nJUNK = junk text in that run, . = clean.  First columns: the earlier runs (seed 42).  Last columns: the new runs.")
print("%-12s" % "clip" + "".join("%10s" % n for n, _ in runs))
for i in ids:
    print("%-12s" % i + "".join("%10s" % mark(t, i) for _, t in runs))
print("%-12s" % "junk clips" + "".join("%10d" % sum(1 for i in ids if i in t and junk.search(t[i])) for _, t in runs))
print("%-12s" % "clips run" + "".join("%10d" % sum(1 for i in ids if i in t) for _, t in runs))
three = [t for n, t in runs if n.startswith(".5k25 s")]
if three:
    print("\nat 0.5 / 25: clips with junk in at least one of the %d new seeds: %d of %d" % (len(three), sum(1 for i in ids if any(i in t and junk.search(t[i]) for t in three)), len(ids)))
print("\nthe junk at 0.5 / 25 in the new runs, with the words around it:")
for n, t in runs:
    if n.startswith(".5k25 s"):
        for i in ids:
            m = junk.search(t.get(i, ""))
            if m:
                print("  %s  %s: ...%s..." % (n, i, t[i][max(0, m.start() - 60):m.end() + 60]))
PY
echo "=== junk clip test finished $(date)"
