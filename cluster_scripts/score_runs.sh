#!/bin/bash
# Score the two full runs on the 438 validation clips, the same way as the base model.
set -o pipefail
mkdir -p ~/training_logs/eval
exec > >(tee -a ~/training_logs/eval/score_runs.log) 2>&1
M=$HOME/models/hibiki-zero
RUNS=/mnt/localssd/$USER/ft_work/runs
OUT=/mnt/localssd/$USER/eval_runs
MAN=$HOME/pairdata/manifest.jsonl
VAL=/mnt/localssd/$USER/val
echo "=== checks, $(date)"
bad=0
for f in ~/code/run_model.py ~/code/transcribe_outputs.py ~/code/score.py ~/validation.txt $MAN $VAL \
  ~/runs/base_val/outputs.jsonl ~/runs/base_val/asr.jsonl ~/checkpoints/full_sft_A/step_2000.safetensors \
  $RUNS/full_sft_B/export/model.safetensors $RUNS/full_sft_A/export/model.safetensors \
  $M/config.json $M/tokenizer_spm_48k_multi6_2.model $M/mimi-pytorch-e351c8d8@125.safetensors; do
  [ -e "$f" ] || { echo "MISSING: $f"; bad=1; }
done
[ $bad = 0 ] || { echo "stopped: something is missing, nothing was run"; exit 1; }
echo "all files are there"
mkdir -p $OUT
python ~/code/score.py --run ~/runs/base_val --manifest $MAN > ~/training_logs/eval/base_val.txt || exit 1
for V in B A; do
  R=$OUT/full_sft_${V}_val
  echo "=== pair set $V, started $(date)"
  python ~/code/run_model.py --ids ~/validation.txt --manifest $MAN --audio-root $VAL \
    --config-path $M/config.json --tokenizer $M/tokenizer_spm_48k_multi6_2.model \
    --mimi-weight $M/mimi-pytorch-e351c8d8@125.safetensors \
    --model-weight $RUNS/full_sft_$V/export/model.safetensors --out $R || exit 1
  python ~/code/transcribe_outputs.py --run $R || exit 1
  python ~/code/score.py --run $R --manifest $MAN --compare ~/runs/base_val/scores.json > ~/training_logs/eval/full_sft_${V}_val.txt || exit 1
  mkdir -p ~/training_logs/eval/full_sft_${V}_val
  cp $R/outputs.jsonl $R/asr.jsonl $R/scores.json $R/entity_errors.csv $R/run_info.json ~/training_logs/eval/full_sft_${V}_val/
  echo "=== pair set $V, finished $(date)"
done
python - <<'PY'
import json, os
names = ["base", "B", "A"]
paths = [os.path.expanduser("~/runs/base_val")] + ["/mnt/localssd/%s/eval_runs/full_sft_%s_val" % (os.environ["USER"], v) for v in "BA"]
s = [json.load(open(p + "/scores.json", encoding="utf-8")) for p in paths]
for view in ("speech", "text stream"):
    print("\n%-34s" % view + "".join("%9s" % n for n in names))
    for k in s[0][view]:
        row = [x[view].get(k) for x in s]
        row = [r["value"] if isinstance(r, dict) else r for r in row]
        print("%-34s" % k.split(":")[-1] + "".join("%9s" % r for r in row))
print("\n%-34s" % "ended by the model" + "".join("%9s" % x["ended_by_model"] for x in s))
PY
