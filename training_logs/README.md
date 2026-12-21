# Training and scoring logs

> **Public copy:** the volunteers' rows are removed from the per-clip files in `eval/`. The score files are unchanged and cover every clip. See [NOT_INCLUDED.md](../NOT_INCLUDED.md).

Copied from the training cluster as they were written (`evidence/` excepted). Paths inside them are the cluster's.

| Here | What it is |
|---|---|
| `find_round1.log`, `find_round2.log`, `results_sft.csv`, `best_sft.json` | supervised trials: learning rate, then pair set (500 steps each) |
| `full_sft_A.log`, `full_sft_B.log` | the two full supervised runs, one line per step |
| `grpo_trials.log`, `results_grpo.csv`, `best_grpo.json` | GRPO trials (60 updates each) |
| `grpo_full.log`, `grpo_full2.log`, `grpo_full3.log` | the three full GRPO runs; the third is the submitted model |
| `runs/<name>/` | per run: `run.json` (settings, pair manifest and its SHA-256, base weights, GPU), `log.jsonl` (every step), `eval.jsonl` (dev loss and quick scores) |
| `eval/<run>/` | per scored run: `outputs.jsonl` (the model's text stream and word times), `asr.jsonl` (Whisper's transcript of the generated audio), `scores.json`, `entity_errors.csv` (every name or number not found), `run_info.json` |
| `eval/<run>.txt` | the score report of that run, as printed |
| `eval/score_*.log` | the logs of the scoring scripts |
| `container_check_final.log`, `container_check_final_report.json` | the organisers' container check on the submitted image |
| `environment/` | the machine, `pip freeze`, and `sha256.txt`: the SHA-256 of the dataset manifest, the weights, the configs and the image, computed on the cluster. The manifest's is that of the submission's `dataset/manifest.jsonl` |
| `evidence/` | three checks made on the team's PC, not on the cluster: `rebuild_check.txt` (the Part A dataset rebuilt from its sources: checksums of the rebuilt and the delivered files, and the validator's result), `alignment_check.txt` (the report of `pairs/check_alignment.py` on the 71,747 Bulbul clips), `entity_density.py` and `entity_density.txt` (the share of sentences that hold a name, a number, an amount or a digit string, per source) |

Runs in `runs/`: `find_sft_*` and `find_grpo_*` are the trials; `full_sft_A` and `full_sft_B` the supervised
runs; `full_grpo_lr2e-6` and `full_grpo_lr1e-5_a0.1` the two GRPO runs that were stopped; `full_grpo` the third
GRPO run, the submitted model; `smoke_*` the 50-step smoke test. `full_grpo_lr2e-6/` and `full_grpo_lr1e-5_a0.1/`
at the top level are the copies that `grpo_full2.sh` and `grpo_full3.sh` saved when they set the stopped runs
aside; their files are identical to those in `runs/`.

Runs in `eval/`: names ending in `_val` are the 438 validation clips and `_test` the 415 test clips.
`base_*` is the unchanged base checkpoint; `full_sft_A_*` and `full_sft_B_*` the supervised runs;
`full_grpo3_A_*` GRPO run 3 at the base sampling; `grpo3_t05k25_*` the same weights with the text stream at
temperature 0.5, top-k 25 (the submitted setting); `grpo3_t05k50`, `grpo3_t065k25`, `grpo3_t08k25` and
`sftA_t05k50` the other sampling settings tried; `junk_*` the 38 junk-prone validation clips generated again
with other seeds; `grpo3_t05k25_val_seed1` and `grpo3_t05k25_val_seed2` the submitted setting on all 438 validation
clips with decoding seeds 1 and 2 (`cluster_scripts/score_seeds.sh`, log `eval/score_seeds.log`).

`full_sft_A_val` and `full_sft_B_val` were first scored with an earlier version of `score.py`: `scores.json` and
`<run>.txt` there are that version's. `scores_newscore.json` and `<run>_newscore.txt` are the final scorer's
result on the same saved outputs; for run B it was computed afterwards, off the cluster. Every other run was
scored with the final scorer only.

**Names by kind.** `score.py` scores names as one pooled kind. The split into persons, places, organisations,
products and other names (Tables 5 and 6 of the report) is not a run of its own: `../names_split/` computes it
from three saved test runs here, `eval/base_test`, `eval/full_sft_A_test` and `eval/grpo3_t05k25_test` (their
`outputs.jsonl` and `asr.jsonl`), and writes `names_split.json` (the figures of both tables) and
`name_labels.tsv` (every name word with its kind and whether it was found). Whether a word counts as found is
`score.py`'s own result, so the five kinds add up to the pooled name score of `eval/<run>/scores.json`: 896
name words, 246 missed by the base and 206 by the final model in the speech. Run on these folders, the two
scripts write both files again byte for byte (`../names_split/README.md`).

## How these files left the cluster, and the listening checks

Three helper scripts in `../cluster_scripts/` made no score; they are kept so that the origin of the files here
and two checks of the report can be followed. They are copied unchanged from the cluster.

| Script | What it did | What here comes from it |
|---|---|---|
| `make_bundle.sh` | packed what the report and this repository needed from the cluster into one file: machine and software, a listing of the files, the pair and token-grid manifests, the fine-tuner and scripts as they were on the cluster, the configs, the container-check outputs and the SHA-256 of the manifest, weights, configs and image. It stops without packing if it finds an access token. No audio, no weights | `environment/` (`machine.txt`, `pip_freeze.txt`, `sha256.txt`), `../configs/`, `../pair_manifests/` and the logs here |
| `make_listen.sh` | kept GRPO checkpoints 200, 300 and 400, and collected 8 validation clips of the Hindi, the base, supervised A and GRPO run 3 for listening | nothing; the clips were listened to only |
| `make_listen2.sh` | for GRPO run 3 at text temperature 0.5, top-k 25, listed the clips whose text stream holds junk tokens (the same rule as `score_seeds.sh`) and wrote, per clip, the reference, the three models' text and the speech transcript, with the audio for listening | nothing scored: this is how the junk clip rec-018998 and its invented phrase ("PAN card", report Appendix E) were found |

The seed runs (`eval/grpo3_t05k25_val_seed*`, `eval/score_seeds.log`) were packed and copied separately, after
`make_bundle.sh` had run.
