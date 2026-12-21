# Model card: Team 2477's Hindi to English streaming speech translation model

> **Public copy:** the weights are not published, and the volunteers' rows are removed from the saved outputs, so the scores cannot be recomputed from this repository alone. See [NOT_INCLUDED.md](NOT_INCLUDED.md).

## What it is

A streaming speech-to-speech translation model: it hears Hindi speech and speaks the English translation while
the speaker is still talking. It is Sarvam's base checkpoint for this problem statement (Kyutai's Hibiki-Zero
3B, fine-tuned by Sarvam for Hindi to English), fine-tuned further by Team 2477 on the team's own Part A
dataset. One model does the whole task: no speech recogniser, no text translator, no synthesiser and no
language model stands before, after or beside it.

| | |
|---|---|
| Architecture | Hibiki-Zero 3B, unchanged: main transformer of 28 layers (width 2048), depth transformer of 6 layers (width 1024), 3.13 B parameters, bf16 |
| Audio | Mimi codec, 24 kHz, 12.5 frames per second, 16 codebooks per stream (Hindi in, English out) |
| Text | SentencePiece, 48,000 pieces; the model writes its English as an inner text stream while it speaks |
| Output voice | the Bulbul `shubh` voice, as in the base checkpoint |
| Input | Hindi speech, one speaker, clips of up to 60 s |
| File | `model.safetensors`, 6,263,420,376 bytes, SHA-256 `f62652641bfd44c487ae45fe7be9b5711efb859d3bfe13ea6b2715f257aa7767`: the LoRA adapters merged into the base weights, same tensor names, shapes and dtypes as the base file |
| Config | `configs/final_config.json`: the upstream Hibiki-Zero config with the text stream sampled at temperature 0.5, top-k 25 (audio: 0.8, 250, unchanged) |
| Where | not published |

## How it was trained

Two stages, both with LoRA (rank 128, scaling 2.0, every linear layer; 297.3 M trained parameters) on one H100:

1. **Supervised**, 2,000 steps at batch 16 and learning rate 1e-4, on 18,968 pairs: our Hindi audio, and our
   reference English spoken by Bulbul v3 and placed on the Hindi timeline 3.0 to 4.5 s after each Hindi
   sentence starts (the base checkpoint's own measured timing).
2. **GRPO**, 500 updates at learning rate 1e-5: the model's own sampled translations are scored with BLEU
   against our reference English at every 8th Hindi word, and better-scoring samples are reinforced. We
   widened the paper's reference for a partial translation so that speaking early is rewarded.

`TRAINING.md` has every setting, the trials that led to them, the two GRPO runs that were stopped, and the
commands. Training data: only the Part A dataset (`data_card.md`). Every record of 79 speakers (6 team
speakers, 69 IndicVoices speakers, 4 HiACC speakers; 943 records) was held out and never trained on; the
validation clips come from 41 of them and the test clips from the other 38.

## Scores

**Test set: 415 clips (3.04 h) of held-out speakers, scored once, after every setting had been chosen on the
separate 438 validation clips.** The base column is Sarvam's checkpoint, unchanged, run through the same
scripts. Scores are from `eval/score.py`; the generated **audio** is transcribed with Whisper large-v3 and
compared with the dataset's reference English, so recognition errors count against the model. BLEU has a 95 %
range of about +/-1.3. "kept" is the share of the reference's items found in the output.

| On the recognised speech | base (unchanged) | **submitted** | supervised only (A) | GRPO at the base sampling | supervised, pair set B | n |
|---|---|---|---|---|---|---|
| BLEU | 30.77 | **47.29** | 44.31 | 45.22 | 39.23 | |
| BLEU, numbers masked | 31.57 | **47.87** | 44.94 | 45.80 | 39.72 | |
| names kept (%) | 72.54 | **77.01** | 79.35 | 75.11 | 76.56 | 896 |
| names, exact spelling (%) | 64.96 | **69.20** | 70.54 | 66.85 | 67.86 | 896 |
| acronyms and letter codes (%) | 58.79 | **71.43** | 70.88 | 71.98 | 70.33 | 182 |
| amounts, incl. lakh and crore (%) | 82.08 | **97.69** | 91.33 | 93.06 | 93.64 | 173 |
| digit strings: phone, account (%) | 36.42 | **76.85** | 75.62 | 75.00 | 75.62 | 324 |
| other numbers (%) | 77.65 | **85.62** | 84.05 | 85.23 | 84.18 | 765 |
| months and weekdays (%) | 98.47 | **98.98** | 98.98 | 98.98 | 97.45 | 196 |
| negations kept (%) | 90.92 | **95.29** | 94.94 | 93.54 | 91.97 | 573 |
| negations added (count) | 49 | **44** | 52 | 45 | 76 | |
| questions kept (%) | 72.85 | **71.77** | 68.75 | 77.78 | 72.32 | 96 to 151 |
| self-corrected value kept (%) | 88.46 | **92.31** | 96.15 | 92.31 | 92.31 | 26 |
| first English word after the Hindi starts (s) | 3.87 | **2.97** | 3.37 | 2.85 | 2.28 | |
| last English word after the Hindi ends (s) | 2.47 | **2.37** | 2.74 | 2.21 | 2.04 | |
| average lag (s) | 3.02 | **2.57** | 2.98 | 2.51 | 2.06 | |
| LAAL (s) | 3.91 | **3.02** | 3.35 | 2.95 | 2.46 | |
| clips with junk tokens in the text stream | 0 | **1** | 0 | 14 | 0 | 415 |
| clips the model ended itself | 412 | **415** | 415 | 415 | 415 | 415 |

| On the model's own text stream | base (unchanged) | **submitted** | supervised only (A) | GRPO at the base sampling | supervised, pair set B | n |
|---|---|---|---|---|---|---|
| BLEU | 31.63 | **50.77** | 47.22 | 48.52 | 41.97 | |
| names kept (%) | 78.68 | **89.29** | 88.50 | 86.38 | 85.38 | 896 |
| acronyms and letter codes (%) | 62.64 | **84.62** | 80.77 | 81.87 | 76.37 | 182 |
| amounts, incl. lakh and crore (%) | 94.22 | **99.42** | 95.95 | 95.95 | 98.27 | 173 |
| digit strings (%) | 58.64 | **86.73** | 83.64 | 81.79 | 80.56 | 324 |
| other numbers (%) | 84.31 | **95.03** | 92.55 | 93.33 | 92.03 | 765 |
| negations kept (%) | 90.92 | **97.21** | 95.29 | 96.16 | 93.19 | 573 |
| questions kept (%) | 78.71 | **86.45** | 83.87 | 87.10 | 82.58 | 155 |
| LAAL (s) | 4.07 | **3.00** | 3.43 | 2.88 | 2.51 | |

"Questions kept" on the recognised speech leaves out the clips Whisper wrote without any punctuation, so its
count differs between models (124 for the submitted model, 151 for the base).

By source, on the recognised speech (base to submitted):

| Test clips | Records | BLEU | LAAL (s) |
|---|---|---|---|
| team recordings (scripted, dense in names and numbers) | 109 | 24.86 to 52.02 | 6.05 to 5.11 |
| IndicVoices (spontaneous speech) | 287 | 32.88 to 42.96 | 3.53 to 2.72 |
| HiACC (code-switched) | 19 | 52.42 to 59.02 | 3.75 to 2.77 |

Names by kind (Tables 5 and 6 of the report). `score.py` scores names as one pooled kind; `names_split/`
sorts the same 896 name words into five kinds, with `score.py`'s own found or not found for each word, so the
rows add up to the pooled "names kept" above. Speech is the recognised speech, text the model's own text stream.

| Kind | n | speech: base | speech: supervised A | speech: **submitted** (95 % range) | text: base | text: **submitted** |
|---|---|---|---|---|---|---|
| persons | 324 | 77.78 | 88.58 | **84.26** (79.40 to 88.82) | 83.02 | **92.59** |
| places | 240 | 78.33 | 76.25 | **76.67** (69.35 to 83.19) | 83.75 | **89.17** |
| organisations | 271 | 58.30 | 71.22 | **66.42** (60.07 to 73.05) | 66.79 | **85.24** |
| products and brands | 48 | 85.42 | 77.08 | **87.50** (76.79 to 96.08) | 87.50 | **89.58** |
| other | 13 | 84.62 | 84.62 | **84.62** (63.64 to 100.00) | 92.31 | **92.31** |
| all names | 896 | 72.54 | 79.35 | **77.01** (73.83 to 80.50) | 78.68 | **89.29** |

The submitted model misses 206 name words in the speech (the base 246). 114 of the 206 are in its text stream
and are lost between the text and the recognised speech. 12 of the 56 missed place words are "Green" and "View"
of Green View Apartments: the model writes them correctly at all six mentions and the recogniser joins them into
"Greenview". Every name word with its kind and result is in `names_split/name_labels.tsv`.

Every number above can be recomputed from the saved outputs in `training_logs/eval/<run>/` with
`python eval/score.py --run <folder> --manifest <manifest.jsonl>`, and the names by kind with the two scripts
in `names_split/` (its `README.md`).

### What the comparison shows

- **Against the base**: +16.5 BLEU with the lag (LAAL) 0.9 s shorter. Amounts rise from 82 % to 98 %, phone and
  account numbers from 36 % to 77 %, acronyms from 59 % to 71 %, negations from 91 % to 95 %.
- **Latency against accuracy**: pair set B (English placed one second earlier in training) gives the shortest
  lag, 2.46 s, at 39.2 BLEU; the supervised model on pair set A gives 44.3 BLEU at 3.35 s; GRPO on top of A
  moves both the right way, to 47.3 BLEU at 3.02 s. We submit the last: it is 8 BLEU above B for 0.56 s more lag.

### How much the decoding seed moves the scores

Every score above uses decoding seed 42. The submitted model (same weights, text 0.5 / 25) was run again on all
438 validation clips with seeds 1 and 2, through the same scoring chain (`cluster_scripts/score_seeds.sh`; runs
`training_logs/eval/grpo3_t05k25_val_seed1` and `_seed2`, log `training_logs/eval/score_seeds.log`). The test
clips were not used. On the recognised speech:

| Validation, recognised speech | seed 42 | seed 1 | seed 2 | max - min |
|---|---|---|---|---|
| BLEU | 45.30 | 45.58 | 45.49 | 0.28 |
| names kept (%) | 79.04 | 79.25 | 79.68 | 0.64 |
| amounts kept (%) | 95.54 | 94.55 | 93.56 | 1.98 |
| digit strings kept (%) | 74.21 | 73.68 | 74.21 | 0.53 |
| negations kept (%) | 93.63 | 95.42 | 95.42 | 1.79 |
| LAAL (s) | 3.17 | 3.18 | 3.12 | 0.06 |
| clips with junk tokens in the text stream | 1 | 1 | 2 | |

The seed moves BLEU by at most 0.28 and LAAL by at most 0.06 s, far less than the gaps between the models
compared above (2.98 BLEU between the submitted and the supervised model on the test set).

## Licence

The base checkpoint is a modified version of Hibiki-Zero 3B by Kyutai, licensed under CC BY-NC-SA 4.0, and
Sarvam released it under the same licence. These weights are a further modification and fall under the same
licence. They are not published: the competition rules limit models made from the base checkpoint
to the competition.
