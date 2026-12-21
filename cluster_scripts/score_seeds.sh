#!/bin/bash
# The submitted model (final weights, text temperature 0.5 / top-k 25) on the 438 validation clips again, with
# decoding seeds 1 and 2, to show how much the scores move with the seed. Seed 42 is grpo3_t05k25_val.
# Validation only: the test set stays scored once.
set -o pipefail
mkdir -p ~/training_logs/eval
exec > >(tee -a ~/training_logs/eval/score_seeds.log) 2>&1
export M=$HOME/models/hibiki-zero
export OUT=/mnt/localssd/$USER/eval_runs
export MAN=$HOME/pairdata/manifest.jsonl
export IDS=$HOME/validation.txt
W=$HOME/models/final/model.safetensors
CFG=$HOME/models/final/config.json
SEED42=$HOME/training_logs/eval/grpo3_t05k25_val/scores.json
echo "=== seed test starts $(date)"
pgrep -u $USER -f "run_model.py|main.py run_full" > /dev/null && { echo "another model run is still going: stopped"; exit 1; }
python ~/code/score.py --self-test | tail -1 | grep -q "47 checks" || { echo "score.py is not the new version: stopped"; exit 1; }
for f in $W $CFG $M/config.json $M/tokenizer_spm_48k_multi6_2.model "$M/mimi-pytorch-e351c8d8@125.safetensors" $MAN $IDS $SEED42; do
  [ -s "$f" ] || { echo "MISSING: $f"; exit 1; }
done
[ "$(sha256sum $W | cut -d' ' -f1)" = f62652641bfd44c487ae45fe7be9b5711efb859d3bfe13ea6b2715f257aa7767 ] || { echo "weights are not the submitted ones: stopped"; exit 1; }
[ "$(sha256sum $CFG | cut -d' ' -f1)" = f3d9d92833dd212df2c5a1b84eb5cdb4a8b430914bdc7b2adc0ea784cf829e05 ] || { echo "config is not the submitted one: stopped"; exit 1; }
export AUD=$(python - <<'PY'
import json, os
E = os.environ
ids = open(E["IDS"]).read().split()
want, rows = set(ids), {}
with open(E["MAN"], encoding="utf-8") as f:
    for line in f:
        if line.strip():
            r = json.loads(line)
            if r["id"] in want:
                rows[r["id"]] = r["audio"]
for root in ("/mnt/localssd/%s/val" % E["USER"], "/mnt/localssd/%s/hindi" % E["USER"]):
    if len(ids) == 438 and len(rows) == 438 and all(os.path.exists(os.path.join(root, a)) for a in rows.values()):
        print(root)
        break
PY
)
[ -n "$AUD" ] || { echo "the 438 validation WAVs are not under /mnt/localssd/$USER/val or /hindi: stopped (send this output)"; exit 1; }
echo "validation audio: $AUD"
one() {   # name, seed
  R=$OUT/$1
  echo "=== $1 starts $(date)"
  python ~/code/run_model.py --ids $IDS --manifest $MAN --audio-root $AUD \
    --config-path $CFG --tokenizer $M/tokenizer_spm_48k_multi6_2.model \
    --mimi-weight "$M/mimi-pytorch-e351c8d8@125.safetensors" --model-weight $W --seed $2 --out $R || return 1
  python ~/code/transcribe_outputs.py --run $R || return 1
  python ~/code/score.py --run $R --manifest $MAN --compare $SEED42 > ~/training_logs/eval/$1.txt || return 1
  mkdir -p ~/training_logs/eval/$1
  cp $R/outputs.jsonl $R/asr.jsonl $R/scores.json $R/entity_errors.csv $R/run_info.json ~/training_logs/eval/$1/
  echo "=== $1 done $(date)"
}
one grpo3_t05k25_val_seed1 1 || echo "FAILED: grpo3_t05k25_val_seed1"
one grpo3_t05k25_val_seed2 2 || echo "FAILED: grpo3_t05k25_val_seed2"
python - <<'PY'
import json, os, re, statistics
ev = os.path.expanduser("~/training_logs/eval/")
runs = [("seed 42", "grpo3_t05k25_val"), ("seed 1", "grpo3_t05k25_val_seed1"), ("seed 2", "grpo3_t05k25_val_seed2")]
runs = [(n, ev + d) for n, d in runs if os.path.exists(ev + d + "/scores.json")]
s = [json.load(open(p + "/scores.json", encoding="utf-8")) for _, p in runs]
junk = re.compile(r"<\|[^|]*\|>|\ufffd|[^\x00-\x7f\u2018\u2019\u201c\u201d\u2014\u2013\u2026\u20b9]")
num = lambda v: v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
for view in ("speech", "text stream"):
    print("\n%-30s" % ("VALIDATION, " + view) + "".join("%10s" % n for n, _ in runs) + "%10s%10s" % ("mean", "max-min"))
    for k in s[0][view]:
        row = [x[view].get(k) for x in s]
        row = [r["value"] if isinstance(r, dict) else r for r in row]
        v = [num(r) for r in row]
        extra = ("%10.2f%10.2f" % (statistics.mean(v), max(v) - min(v))) if len(v) > 1 and all(x is not None for x in v) else ""
        print("%-30s" % k.split(":")[-1] + "".join("%10s" % r for r in row) + extra)
row = []
for _, p in runs:
    with open(p + "/outputs.jsonl", encoding="utf-8") as f:
        row.append(sum(1 for line in f if line.strip() and junk.search(json.loads(line)["text"])))
print("\n%-30s" % "clips with junk tokens" + "".join("%10s" % r for r in row))
print("%-30s" % "ended by the model" + "".join("%10s" % x["ended_by_model"] for x in s))
print("%-30s" % "records" + "".join("%10s" % x["records"] for x in s))
PY
du -sh ~ | sed 's/^/home folder: /'
echo "=== seed test finished $(date)"
