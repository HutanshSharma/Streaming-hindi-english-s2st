#!/bin/bash
# Second decoding test on the 438 validation clips, GRPO weights only: two more text sampling settings.
set -o pipefail
exec > >(tee -a ~/training_logs/eval/score_decode2.log) 2>&1
M=$HOME/models/hibiki-zero
OUT=/mnt/localssd/$USER/eval_runs
MAN=$HOME/pairdata/manifest.jsonl
VAL=/mnt/localssd/$USER/val
GRPO=/mnt/localssd/$USER/ft_work/runs/full_grpo/export/model.safetensors
echo "=== second decoding test starts $(date)"
pgrep -u $USER -f "run_model.py|main.py run_full" > /dev/null && { echo "another model run is still going: stopped"; exit 1; }
for f in $GRPO $M/config.json $OUT/full_sft_A_val/scores.json $OUT/grpo3_t05k50_val/scores.json; do
  [ -s "$f" ] || { echo "MISSING: $f"; exit 1; }
done
python - <<'PY' || { echo "could not write the edited config files: stopped"; exit 1; }
import json, os
cfg = json.load(open(os.path.expanduser("~/models/hibiki-zero/config.json"), encoding="utf-8"))
for tag, temp, topk in (("t05k25", 0.5, 25), ("t065k25", 0.65, 25)):
    c = json.loads(json.dumps(cfg))
    c["lm_gen_config"]["temp_text"], c["lm_gen_config"]["top_k_text"] = temp, topk
    json.dump(c, open(os.path.expanduser("~/models/decode_cfg/config_%s.json" % tag), "w", encoding="utf-8"), indent=1)
    print("written config_%s.json:" % tag, c["lm_gen_config"])
PY
one() {   # name, config tag
  R=$OUT/$1
  echo "=== $1 starts $(date)"
  python ~/code/run_model.py --ids ~/validation.txt --manifest $MAN --audio-root $VAL \
    --config-path ~/models/decode_cfg/config_$2.json --tokenizer $M/tokenizer_spm_48k_multi6_2.model \
    --mimi-weight $M/mimi-pytorch-e351c8d8@125.safetensors --model-weight $GRPO --out $R || return 1
  python ~/code/transcribe_outputs.py --run $R || return 1
  python ~/code/score.py --run $R --manifest $MAN --compare $OUT/full_sft_A_val/scores.json > ~/training_logs/eval/$1.txt || return 1
  mkdir -p ~/training_logs/eval/$1
  cp $R/outputs.jsonl $R/asr.jsonl $R/scores.json $R/entity_errors.csv $R/run_info.json ~/training_logs/eval/$1/
  echo "=== $1 done $(date)"
}
one grpo3_t05k25_val t05k25 || echo "FAILED: grpo3_t05k25_val"
one grpo3_t065k25_val t065k25 || echo "FAILED: grpo3_t065k25_val"
python - <<'PY'
import json, os, re
out = "/mnt/localssd/%s/eval_runs/" % os.environ["USER"]
runs = [("SFT", "full_sft_A_val"), ("G t.5k50", "grpo3_t05k50_val"), ("G t.5k25", "grpo3_t05k25_val"),
        ("G t.65k25", "grpo3_t065k25_val"), ("G t.8k25", "grpo3_t08k25_val")]
runs = [(n, out + d) for n, d in runs if os.path.exists(out + d + "/scores.json")]
s = [json.load(open(p + "/scores.json", encoding="utf-8")) for _, p in runs]
junk = re.compile(r"<\|[^|]*\|>|\ufffd|[^\x00-\x7f\u2018\u2019\u201c\u201d\u2014\u2013\u2026\u20b9]")
for view in ("speech", "text stream"):
    print("\n%-30s" % view + "".join("%10s" % n for n, _ in runs))
    for k in s[0][view]:
        row = [x[view].get(k) for x in s]
        row = [r["value"] if isinstance(r, dict) else r for r in row]
        print("%-30s" % k.split(":")[-1] + "".join("%10s" % r for r in row))
row = []
for _, p in runs:
    with open(p + "/outputs.jsonl", encoding="utf-8") as f:
        row.append(sum(1 for line in f if line.strip() and junk.search(json.loads(line)["text"])))
print("\n%-30s" % "clips with junk tokens" + "".join("%10s" % r for r in row))
print("%-30s" % "ended by the model" + "".join("%10s" % x["ended_by_model"] for x in s))
PY
echo "=== second decoding test finished $(date)"
