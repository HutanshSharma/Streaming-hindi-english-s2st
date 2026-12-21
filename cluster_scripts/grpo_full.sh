#!/bin/bash
# Full GRPO run (500 updates, alpha 0.3) from the full SFT run on pair set A. Safe to start again: it resumes.
set -o pipefail
export NO_TORCH_COMPILE=1
exec > >(tee -a ~/training_logs/grpo_full.log) 2>&1
FT="--work /mnt/localssd/$USER/ft_work --upstream $HOME/models/hibiki-zero --weights $HOME/models/sarvam-base/model.safetensors --hindi-audio /mnt/localssd/$USER/hindi --hindi-manifest $HOME/pairdata/manifest.jsonl"
RUNS=/mnt/localssd/$USER/ft_work/runs
cd ~/finetuner_initial || exit 1
sed -i -E 's/"use_find_best": true/"use_find_best": false/; s/"alpha": [0-9.]+, "n_words"/"alpha": 0.3, "n_words"/' run_full/config.json
grep -o '"use_find_best": [a-z]*\|"alpha": [0-9.]*\|"variant": "[A-D]"\|"updates": [0-9]*' run_full/config.json | paste -s -d' '
ls -la $RUNS/full_sft
echo "=== full GRPO started $(date)"
python main.py run_full --stage grpo $FT || { echo "full GRPO stopped with an error"; exit 1; }
mkdir -p ~/checkpoints/full_grpo_A
cp $RUNS/full_grpo/ckpt/step_500.safetensors $RUNS/full_grpo/run.json $RUNS/full_grpo/log.jsonl $RUNS/full_grpo/eval.jsonl ~/checkpoints/full_grpo_A/
rsync -a --exclude ckpt --exclude export $RUNS ~/training_logs/
echo "=== full GRPO finished $(date)"
