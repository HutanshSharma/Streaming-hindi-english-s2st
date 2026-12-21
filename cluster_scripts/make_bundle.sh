#!/bin/bash
# Pack what the report, the slides and the code repository need from the cluster into one file:
# logs, scores, pair manifests, settings and scripts. No audio, no weights, no tokens.
B=$HOME/report_bundle
L=/mnt/localssd/$USER
mkdir -p $B/pairs $B/scripts $B/configs $B/checks $B/ft_codes
echo "=== bundle starts $(date)"

echo "1. machine and software"
{ date; uname -sr; python --version; nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader; squeue --me; } > $B/machine.txt 2>&1
pip freeze > $B/pip_freeze.txt 2>&1
ls -lR ~/checkpoints ~/models ~/submission ~/pairdata > $B/files_in_home.txt 2>&1
ls -l $L $L/ft_work $L/ft_work/runs $L/ft_work/codes $L/ft_work/codes/* $L/eval_runs > $B/files_on_local_disk.txt 2>&1

echo "2. pair sets: manifests and build reports"
for f in $(find ~/pairs $L/pairs $L/pairs_* -maxdepth 2 \( -name pairs_manifest.jsonl -o -name build_info.json -o -name skipped.jsonl \) 2>/dev/null); do
  d=$B/pairs/$(basename $(dirname $f)); mkdir -p $d; cp -n $f $d/
done
for f in $(find $L/ft_work/codes -maxdepth 2 \( -name '*.jsonl' -o -name '*.json' \) -size -200M 2>/dev/null); do
  d=$B/ft_codes/$(basename $(dirname $f)); mkdir -p $d; cp -n $f $d/
done
du -sh $B/pairs/* $B/ft_codes/* 2>/dev/null

echo "3. the fine-tuner as it is on the cluster, without its work folder"
tar -cf - -C ~ --exclude=finetuner_initial/work --exclude=__pycache__ finetuner_initial | tar -xf - -C $B/

echo "4. scripts and settings"
cp ~/*.sh $B/scripts/ 2>/dev/null
tar -cf - -C ~ --exclude=__pycache__ code | tar -xf - -C $B/
cp ~/models/final/config.json $B/configs/final_config.json
cp ~/models/hibiki-zero/config.json $B/configs/base_config.json
cp ~/models/decode_cfg/*.json $B/configs/ 2>/dev/null

echo "5. container checks"
cp -r ~/check_sqsh_final $B/checks/ 2>/dev/null
cp -r ~/check_sqsh_out $B/checks/ 2>/dev/null
cp -r ~/check_url_out $B/checks/ 2>/dev/null

echo "6. checksums (several minutes)"
sha256sum ~/pairdata/manifest.jsonl ~/models/final/model.safetensors ~/models/final/config.json ~/models/sarvam-base/model.safetensors \
  ~/models/hibiki-zero/* ~/submission/2477.sqsh > $B/sha256.txt 2>&1
cat $B/sha256.txt

echo "7. token scan"
if grep -rIlE "hf_[A-Za-z0-9]{20,}" $B ~/training_logs; then
  echo "TOKEN FOUND in the files above: nothing packed. Stopped."; exit 1
fi
echo "no token found"

echo "8. pack"
du -sh $B ~/training_logs
tar -czf ~/report_bundle.tgz -C ~ report_bundle training_logs
ls -lh ~/report_bundle.tgz
du -sh ~ | sed 's/^/home folder: /'
echo "=== bundle finished $(date)"
