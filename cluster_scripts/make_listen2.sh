#!/bin/bash
# Listening clips for the GRPO weights at text temperature 0.5, top-k 25: the junk clip(s) and the 8 usual clips.
OUT=/mnt/localssd/$USER/eval_runs
for d in grpo3_t05k25_val full_grpo3_A_val full_sft_A_val; do
  [ -s $OUT/$d/outputs.jsonl ] || { echo "MISSING: $OUT/$d/outputs.jsonl"; exit 1; }
done
mkdir -p ~/listen2/hindi ~/listen2/A_sft ~/listen2/grpo_default ~/listen2/grpo_t05k25
python - > ~/listen2/ids.txt <<'PY' || { echo "could not list the clips: stopped"; exit 1; }
import json, os, re
out = "/mnt/localssd/%s/eval_runs/" % os.environ["USER"]
def load(p):
    with open(p, encoding="utf-8") as f:
        return {r["id"]: r for r in map(json.loads, filter(str.strip, f))}
junk = re.compile(r"<\|[^|]*\|>|\ufffd|[^\x00-\x7f\u2018\u2019\u201c\u201d\u2014\u2013\u2026\u20b9]")
new, asr = load(out + "grpo3_t05k25_val/outputs.jsonl"), load(out + "grpo3_t05k25_val/asr.jsonl")
old, sft = load(out + "full_grpo3_A_val/outputs.jsonl"), load(out + "full_sft_A_val/outputs.jsonl")
man = load(os.path.expanduser("~/pairdata/manifest.jsonl"))
bad = [i for i in sorted(new) if junk.search(new[i]["text"])]
usual = ["rec-017887", "rec-017650", "rec-019034", "rec-013278", "rec-002919", "rec-001934", "rec-000116", "rec-005358"]
ids = bad + [i for i in usual if i not in bad]
with open(os.path.expanduser("~/listen2/texts.txt"), "w", encoding="utf-8") as f:
    for i in ids:
        f.write("=== %s%s  (%.1f s)\n" % (i, "  JUNK CLIP" if i in bad else "", man[i]["duration"]))
        f.write("reference      : %s\n" % " ".join(s["en_text"] for s in man[i]["sentences"]))
        f.write("supervised A   : %s\n" % sft[i]["text"])
        f.write("GRPO default   : %s\n" % old[i]["text"])
        f.write("GRPO 0.5 / 25  : %s\n" % new[i]["text"])
        f.write("  as heard     : %s\n\n" % asr[i]["asr_text"])
print("\n".join(ids))
PY
for i in $(cat ~/listen2/ids.txt); do
  cp /mnt/localssd/$USER/val/audio/${i:4:3}/$i.wav ~/listen2/hindi/ || echo "MISSING hindi $i"
  cp $OUT/full_sft_A_val/wav/$i.wav ~/listen2/A_sft/ || echo "MISSING A_sft $i"
  cp $OUT/full_grpo3_A_val/wav/$i.wav ~/listen2/grpo_default/ || echo "MISSING grpo_default $i"
  cp $OUT/grpo3_t05k25_val/wav/$i.wav ~/listen2/grpo_t05k25/ || echo "MISSING grpo_t05k25 $i"
done
n=$(wc -l < ~/listen2/ids.txt)
echo "clips: $n, wav files collected: $(find ~/listen2 -name '*.wav' | wc -l) (must be $((n * 4)))"
tar -cf ~/listen2.tar -C ~ listen2
ls -lh ~/listen2.tar
du -sh ~
grep -A5 "JUNK CLIP" ~/listen2/texts.txt
