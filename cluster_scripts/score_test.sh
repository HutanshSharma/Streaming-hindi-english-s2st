#!/bin/bash
# Score the models on the 415 held-out test clips: Sarvam's base, the GRPO weights at text temperature 0.5 / top-k 25,
# then supervised A, GRPO at the default sampling, and supervised B. The test set is for reporting, not for choosing.
set -o pipefail
mkdir -p ~/training_logs/eval
exec > >(tee -a ~/training_logs/eval/score_test.log) 2>&1
export M=$HOME/models/hibiki-zero
export RUNS=/mnt/localssd/$USER/ft_work/runs
export OUT=/mnt/localssd/$USER/eval_runs
export MAN=$HOME/pairdata/manifest.jsonl
export HIN=/mnt/localssd/$USER/hindi
export IDS=$HOME/pairdata/test.txt
export HELD=$HOME/pairdata/held_out.txt
export VALIDS=$HOME/validation.txt
BASE=$HOME/models/sarvam-base/model.safetensors
GRPO=$RUNS/full_grpo/export/model.safetensors
SFTA=$RUNS/full_sft_A/export/model.safetensors
SFTB=$RUNS/full_sft_B/export/model.safetensors
CFG=$HOME/models/decode_cfg/config_t05k25.json
echo "=== test set scoring starts $(date)"
pgrep -u $USER -f "run_model.py|main.py run_full" > /dev/null && { echo "another model run is still going: stopped"; exit 1; }
python ~/code/score.py --self-test | tail -1 | grep -q "47 checks" || { echo "score.py is not the new version: stopped"; exit 1; }
for f in $BASE $GRPO $SFTA $M/config.json $CFG $MAN $IDS $HELD $VALIDS; do
  [ -s "$f" ] || { echo "MISSING: $f"; exit 1; }
done
python - <<'PY' || { echo "the test clips are not ready: stopped"; exit 1; }
import json, os, sys
E = os.environ
ids = open(E["IDS"]).read().split()
held = set(open(E["HELD"]).read().split())
val = set(open(E["VALIDS"]).read().split())
want, rows = set(ids), {}
with open(E["MAN"], encoding="utf-8") as f:
    for line in f:
        if line.strip():
            r = json.loads(line)
            if r["id"] in want:
                rows[r["id"]] = r
no_row = [i for i in ids if i not in rows]
no_wav = [i for i in ids if i in rows and not os.path.exists(os.path.join(E["HIN"], rows[i]["audio"]))]
hours = sum(rows[i]["duration"] for i in ids if i in rows) / 3600
print("test clips: %d (%.2f h) | not in the manifest: %d | Hindi audio missing: %d | not in held_out.txt: %d | also in validation: %d"
      % (len(ids), hours, len(no_row), len(no_wav), sum(1 for i in ids if i not in held), sum(1 for i in ids if i in val)))
if no_wav:
    print("first missing:", [rows[i]["audio"] for i in no_wav[:5]])
ok = len(ids) == 415 and len(set(ids)) == 415 and not no_row and not no_wav and all(i in held for i in ids) and not any(i in val for i in ids)
sys.exit(0 if ok else 1)
PY
table() {
python - <<'PY'
import json, os, re
out = os.environ["OUT"] + "/"
runs = [("base", "base_test"), ("G .5k25", "grpo3_t05k25_test"), ("SFT A", "full_sft_A_test"),
        ("GRPO def", "full_grpo3_A_test"), ("SFT B", "full_sft_B_test")]
runs = [(n, out + d) for n, d in runs if os.path.exists(out + d + "/scores.json")]
if runs:
    s = [json.load(open(p + "/scores.json", encoding="utf-8")) for _, p in runs]
    junk = re.compile(r"<\|[^|]*\|>|\ufffd|[^\x00-\x7f\u2018\u2019\u201c\u201d\u2014\u2013\u2026\u20b9]")
    for view in ("speech", "text stream"):
        print("\n%-30s" % ("TEST SET, " + view) + "".join("%10s" % n for n, _ in runs))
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
    print("%-30s" % "records" + "".join("%10s" % x["records"] for x in s))
PY
}
one() {   # name, weights, config file
  R=$OUT/$1
  echo "=== $1 starts $(date)"
  python ~/code/run_model.py --ids $IDS --manifest $MAN --audio-root $HIN \
    --config-path $3 --tokenizer $M/tokenizer_spm_48k_multi6_2.model \
    --mimi-weight $M/mimi-pytorch-e351c8d8@125.safetensors --model-weight $2 --out $R || return 1
  python ~/code/transcribe_outputs.py --run $R || return 1
  if [ "$1" != base_test ] && [ -s $OUT/base_test/scores.json ]; then
    python ~/code/score.py --run $R --manifest $MAN --compare $OUT/base_test/scores.json > ~/training_logs/eval/$1.txt || return 1
  else
    python ~/code/score.py --run $R --manifest $MAN > ~/training_logs/eval/$1.txt || return 1
  fi
  mkdir -p ~/training_logs/eval/$1
  cp $R/outputs.jsonl $R/asr.jsonl $R/scores.json $R/entity_errors.csv $R/run_info.json ~/training_logs/eval/$1/
  echo "=== $1 done $(date)"
  table
}
one base_test $BASE $M/config.json || echo "FAILED: base_test"
one grpo3_t05k25_test $GRPO $CFG || echo "FAILED: grpo3_t05k25_test"
one full_sft_A_test $SFTA $M/config.json || echo "FAILED: full_sft_A_test"
one full_grpo3_A_test $GRPO $M/config.json || echo "FAILED: full_grpo3_A_test"
if [ -s $SFTB ]; then one full_sft_B_test $SFTB $M/config.json || echo "FAILED: full_sft_B_test"; else echo "supervised B's weights are not there: left out"; fi
du -sh ~ | sed 's/^/home folder: /'
echo "=== test set scoring finished $(date)"
