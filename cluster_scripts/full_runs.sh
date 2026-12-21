#!/bin/bash
# Full 2,000-step runs on pair sets B then A. Safe to start again: a finished set is skipped.
set -o pipefail
export NO_TORCH_COMPILE=1
FT="--work /mnt/localssd/$USER/ft_work --upstream $HOME/models/hibiki-zero --weights $HOME/models/sarvam-base/model.safetensors --hindi-audio /mnt/localssd/$USER/hindi --hindi-manifest $HOME/pairdata/manifest.jsonl"
RUNS=/mnt/localssd/$USER/ft_work/runs
cd ~/finetuner_initial || exit 1
for V in B A; do
  if [ -d "$RUNS/full_sft_$V" ]; then echo "full_sft_$V is already there, skipping"; continue; fi
  sed -i -E 's/"use_find_best": true/"use_find_best": false/; s/"variant": "[A-D]"/"variant": "'"$V"'"/g; s/"lr": 1e-5,/"lr": 1e-4,/' run_full/config.json
  echo "=== full run, pair set $V, started $(date)"
  python main.py run_full --stage sft $FT 2>&1 | tee -a ~/full_sft_$V.log || { echo "run $V stopped with an error"; exit 1; }
  mv "$RUNS/full_sft" "$RUNS/full_sft_$V"
  mkdir -p ~/checkpoints/full_sft_$V
  cp "$RUNS/full_sft_$V/ckpt/step_2000.safetensors" "$RUNS/full_sft_$V/run.json" "$RUNS/full_sft_$V/log.jsonl" "$RUNS/full_sft_$V/eval.jsonl" ~/checkpoints/full_sft_$V/
  rsync -a --exclude ckpt --exclude export "$RUNS" ~/training_logs/
  cp ~/full_sft_*.log ~/training_logs/
  echo "=== full run, pair set $V, finished $(date)"
done
