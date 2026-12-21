#!/bin/bash
# Second full GRPO run from the full SFT run on pair set A: lr 1e-5, alpha 0.1. Safe to start again: it resumes.
set -o pipefail
export NO_TORCH_COMPILE=1
exec > >(tee -a ~/training_logs/grpo_full2.log) 2>&1
FT="--work /mnt/localssd/$USER/ft_work --upstream $HOME/models/hibiki-zero --weights $HOME/models/sarvam-base/model.safetensors --hindi-audio /mnt/localssd/$USER/hindi --hindi-manifest $HOME/pairdata/manifest.jsonl"
RUNS=/mnt/localssd/$USER/ft_work/runs
cd ~/finetuner_initial || exit 1
# keep the first run (lr 2e-6, alpha 0.3) under its own name; otherwise the new run would resume it
if [ -d $RUNS/full_grpo ] && [ ! -e $RUNS/full_grpo_lr2e-6 ]; then
  mv $RUNS/full_grpo $RUNS/full_grpo_lr2e-6 || exit 1
  rsync -a --exclude ckpt --exclude export $RUNS/full_grpo_lr2e-6 ~/training_logs/
fi
sed -i -E 's/"lr": 2e-6/"lr": 1e-5/; s/"alpha": [0-9.]+, "n_words"/"alpha": 0.1, "n_words"/' run_full/config.json
python - <<'PY' || { echo "settings are not as expected: not started"; exit 1; }
import json
c = json.load(open("run_full/config.json")); g = c["grpo"]
print("use_find_best", c["use_find_best"], "| variant", g["variant"], "| lr", g["lr"], "| alpha", g["alpha"], "| updates", g["updates"])
assert c["use_find_best"] is False and g["variant"] == "A" and g["lr"] == 1e-5 and g["alpha"] == 0.1
PY
ls -la $RUNS/full_sft
echo "=== full GRPO 2 started $(date)"
python main.py run_full --stage grpo $FT || { echo "full GRPO 2 stopped with an error"; exit 1; }
mkdir -p ~/checkpoints/full_grpo2_A
cp $RUNS/full_grpo/ckpt/step_500.safetensors $RUNS/full_grpo/run.json $RUNS/full_grpo/log.jsonl $RUNS/full_grpo/eval.jsonl ~/checkpoints/full_grpo2_A/
rsync -a --exclude ckpt --exclude export $RUNS ~/training_logs/
echo "=== full GRPO 2 finished $(date)"
