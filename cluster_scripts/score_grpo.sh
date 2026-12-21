#!/bin/bash
# After GRPO run 3 ends: score its exported model on the 438 validation clips and compare with base and A's SFT model.
set -o pipefail
mkdir -p ~/training_logs/eval/full_sft_A_val ~/training_logs/eval/full_grpo3_A_val
exec > >(tee -a ~/training_logs/eval/score_grpo.log) 2>&1
M=$HOME/models/hibiki-zero
RUNS=/mnt/localssd/$USER/ft_work/runs
OUT=/mnt/localssd/$USER/eval_runs
MAN=$HOME/pairdata/manifest.jsonl
VAL=/mnt/localssd/$USER/val
E=$RUNS/full_grpo/export/model.safetensors
python ~/code/score.py --self-test | tail -1 | grep -q "47 checks" || { echo "score.py is not the new version: stopped"; exit 1; }
for f in ~/code/run_model.py ~/code/transcribe_outputs.py ~/validation.txt $MAN $VAL ~/runs/base_val/outputs.jsonl \
  ~/runs/base_val/asr.jsonl $OUT/full_sft_A_val/outputs.jsonl $OUT/full_sft_A_val/asr.jsonl \
  $M/config.json $M/tokenizer_spm_48k_multi6_2.model $M/mimi-pytorch-e351c8d8@125.safetensors; do
  [ -e "$f" ] || { echo "MISSING: $f"; exit 1; }
done
echo "=== waiting for the training to end, $(date)"
while pgrep -u $USER -f "main.py run_full" > /dev/null; do sleep 60; done
[ -e $RUNS/full_grpo/ckpt/step_500.safetensors ] && [ -s $E ] || { echo "the run ended without update 500 or its export: nothing scored"; exit 1; }
echo "=== training has ended, scoring starts $(date)"
# base and A's SFT run again with the new score.py, so that all three are measured the same way
for R in ~/runs/base_val $OUT/full_sft_A_val; do
  [ -e $R/scores_old_script.json ] || cp $R/scores.json $R/scores_old_script.json
done
python ~/code/score.py --run ~/runs/base_val --manifest $MAN > ~/training_logs/eval/base_val_newscore.txt || exit 1
python ~/code/score.py --run $OUT/full_sft_A_val --manifest $MAN --compare ~/runs/base_val/scores.json > ~/training_logs/eval/full_sft_A_val_newscore.txt || exit 1
R=$OUT/full_grpo3_A_val
python ~/code/run_model.py --ids ~/validation.txt --manifest $MAN --audio-root $VAL \
  --config-path $M/config.json --tokenizer $M/tokenizer_spm_48k_multi6_2.model \
  --mimi-weight $M/mimi-pytorch-e351c8d8@125.safetensors --model-weight $E --out $R || exit 1
python ~/code/transcribe_outputs.py --run $R || exit 1
python ~/code/score.py --run $R --manifest $MAN --compare $OUT/full_sft_A_val/scores.json > ~/training_logs/eval/full_grpo3_A_val.txt || exit 1
cp $R/outputs.jsonl $R/asr.jsonl $R/scores.json $R/entity_errors.csv $R/run_info.json ~/training_logs/eval/full_grpo3_A_val/
cp $OUT/full_sft_A_val/scores.json ~/training_logs/eval/full_sft_A_val/scores_newscore.json
python - <<'PY'
import json, os
names = ["base", "A SFT", "A GRPO"]
out = "/mnt/localssd/%s/eval_runs/" % os.environ["USER"]
paths = [os.path.expanduser("~/runs/base_val"), out + "full_sft_A_val", out + "full_grpo3_A_val"]
s = [json.load(open(p + "/scores.json", encoding="utf-8")) for p in paths]
for view in ("speech", "text stream"):
    print("\n%-34s" % view + "".join("%9s" % n for n in names))
    for k in s[0][view]:
        row = [x[view].get(k) for x in s]
        row = [r["value"] if isinstance(r, dict) else r for r in row]
        print("%-34s" % k.split(":")[-1] + "".join("%9s" % r for r in row))
print("\n%-34s" % "ended by the model" + "".join("%9s" % x["ended_by_model"] for x in s))
PY
echo "=== scoring finished $(date)"
