#!/bin/bash
# GRPO trials (4 x 60 updates), starting from the full SFT run on pair set A.
set -o pipefail
export NO_TORCH_COMPILE=1
exec > >(tee -a ~/training_logs/grpo_trials.log) 2>&1
FT="--work /mnt/localssd/$USER/ft_work --upstream $HOME/models/hibiki-zero --weights $HOME/models/sarvam-base/model.safetensors --hindi-audio /mnt/localssd/$USER/hindi --hindi-manifest $HOME/pairdata/manifest.jsonl"
RUNS=/mnt/localssd/$USER/ft_work/runs
[ -e $RUNS/full_sft_A/ckpt/step_2000.safetensors ] || { echo "MISSING: full_sft_A checkpoint, nothing was run"; exit 1; }
[ -e $RUNS/full_sft ] || ln -s $RUNS/full_sft_A $RUNS/full_sft
ls -la $RUNS/full_sft
cd ~/finetuner_initial || exit 1
echo "=== GRPO trials started $(date)"
python main.py find_best --stage grpo $FT || { echo "GRPO trials stopped with an error"; exit 1; }
rsync -a --exclude ckpt --exclude export $RUNS ~/training_logs/
cp find_best/results_grpo.csv find_best/best_grpo.json ~/training_logs/
echo "=== GRPO trials finished $(date)"
