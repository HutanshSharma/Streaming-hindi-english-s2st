# What is not in this repository

This is the public copy of our competition code. It differs from the submitted version as follows.

| Left out | Why |
|---|---|
| Model weights (ours and the base) | the competition rules limit the base checkpoint, and models made from it, to the competition |
| The Hindi dataset: audio, transcripts, translations | it includes volunteers' voices, recorded with consent for the competition only |
| Volunteers' rows in the logs | `training_logs/eval/*/outputs.jsonl`, `asr.jsonl`, `entity_errors.csv`, `score_junk.log` and `names_split/name_labels.tsv` keep only the public-corpus clips. **The score files are unchanged and still cover every clip** |
| English training audio, its clip lists and transcripts (`pair_manifests/inputs/`, `pairs/bulbul/data/`, the data files of `take_choice/`) | made with Sarvam's APIs, whose outputs may not be published |
| Full training-pair manifests and token grids | bulky, and they contain the dataset's text. `pair_manifests/A/sample_25_rows.jsonl` shows the format |
| Pipeline archives (`archive/` folders, `final_english/corrections.jsonl`) | bulky dataset text |
| The organisers' format validator (`validate_part_a.py`) | theirs to share |

Two other changes: the cluster account name in the logs is replaced by `user`; the private addresses of the dataset and weights are removed from the report. The 131.43 h of clips are longer than the 129.94 h of source speech because of the pauses
added between joined chunks.

**What this means in practice.** The guides in each folder were written for the full version, so some commands name
files that are not here. The code can be read and its self-tests run, but the dataset cannot be rebuilt, the model
cannot be retrained and the test scores cannot be recomputed from this repository alone.
