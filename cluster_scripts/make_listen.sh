#!/bin/bash
# Collect 8 validation clips from each model for listening, keep earlier GRPO checkpoints, and pack the logs for the PC.
grep -q "scoring finished" ~/training_logs/eval/score_grpo.log || { echo "the scoring has not finished yet: run this again later"; exit 1; }
OUT=/mnt/localssd/$USER/eval_runs
for s in 200 300 400; do
  cp -n /mnt/localssd/$USER/ft_work/runs/full_grpo/ckpt/step_$s.safetensors ~/checkpoints/full_grpo3_A/ || echo "MISSING checkpoint $s"
done
rm -rf ~/listen && mkdir -p ~/listen/hindi ~/listen/base ~/listen/A_sft ~/listen/A_grpo
for i in rec-017887 rec-017650 rec-019034 rec-013278 rec-002919 rec-001934 rec-000116 rec-005358; do
  cp /mnt/localssd/$USER/val/audio/${i:4:3}/$i.wav ~/listen/hindi/ || echo "MISSING hindi $i"
  cp ~/runs/base_val/wav/$i.wav ~/listen/base/ || echo "MISSING base $i"
  cp $OUT/full_sft_A_val/wav/$i.wav ~/listen/A_sft/ || echo "MISSING A_sft $i"
  cp $OUT/full_grpo3_A_val/wav/$i.wav ~/listen/A_grpo/ || echo "MISSING A_grpo $i"
done
echo "wav files collected (must be 32): $(find ~/listen -name '*.wav' | wc -l)"
tar -cf ~/listen.tar -C ~ listen
echo "training_logs size: $(du -sh ~/training_logs | cut -f1)"
tar -czf ~/training_logs.tgz -C ~ training_logs
ls -lh ~/listen.tar ~/training_logs.tgz ~/checkpoints/full_grpo3_A/
du -sh ~
