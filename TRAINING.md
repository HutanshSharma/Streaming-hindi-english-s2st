# TRAINING.md: how the submitted model was trained

> **Public copy:** the dataset, weights and most manifests named here are not published. See [NOT_INCLUDED.md](NOT_INCLUDED.md).

The submitted model is Sarvam's base checkpoint (Hibiki-Zero 3B, fine-tuned by Sarvam for Hindi to English)
fine-tuned further by us in two stages, on our Part A dataset only:

1. **Supervised fine-tuning** (LoRA) on 18,968 Hindi/English pairs whose English speech is Bulbul v3;
2. **GRPO** (reinforcement learning on the model's own translations, as in the Hibiki-Zero paper,
   arXiv 2602.11072), started from stage 1.

The LoRA adapters are merged into the weights, so the result is one `model.safetensors` with the same tensors
as the base file. At inference the text stream is sampled at temperature 0.5 with top-k 25 (the base setting is
0.8 and 250); the audio sampling is unchanged. Nothing else stands between the Hindi audio and the English
audio: no recogniser, no translator, no synthesiser.

| | |
|---|---|
| Base checkpoint | `model.safetensors`, 6,263,420,376 bytes, SHA-256 `030931a2aae2e994faef43d195a2f880abec8f27870da73816d861da1945c73e` |
| Config, codec, tokenizer | from `kyutai/hibiki-zero-3b-pytorch-bf16`: `config.json`, `mimi-pytorch-e351c8d8@125.safetensors`, `tokenizer_spm_48k_multi6_2.model` |
| Final weights | `model.safetensors`, 6,263,420,376 bytes, SHA-256 `f62652641bfd44c487ae45fe7be9b5711efb859d3bfe13ea6b2715f257aa7767` |
| Final config | `configs/final_config.json`: the upstream config with `temp_text` 0.5 and `top_k_text` 25 |
| Training data | Part A dataset (private); 943 records of held-out speakers never trained on |
| Hardware | one NVIDIA H100 80 GB (the organisers' cluster), Python 3.10.12, torch 2.9.1+cu128, moshi 0.2.13, hibiki-zero 0.0.4 |
| Seeds | pair placement 0, split 0, supervised run 0, GRPO 0, scoring runs 42 |

All checksums (dataset manifest, weights, configs, image) are in `training_logs/environment/sha256.txt`, all package versions in
`training_logs/environment/pip_freeze.txt`.

## 1. The steps, in the order they ran

| # | Step | Code | Evidence |
|---|---|---|---|
| 1 | Hold out whole speakers for validation and test | `eval/make_split.py` | `eval/validation.txt` (438 records), `eval/test.txt` (415), `eval/held_out.txt` (943), `eval/split_summary.json` |
| 1b | Write the dataset repository's split files from those lists (after training; records unchanged) | `eval/make_hf_splits.py` | `splits/train.jsonl` (18,973), `validation.jsonl` (438), `test.jsonl` (415), `held_out_other.jsonl` (90) |
| 2 | Synthesise the English of every sentence with Bulbul v3 | `pairs/bulbul/bulbul_tts.py` | `pair_manifests/inputs/bulbul_clips.jsonl.gz` |
| 3 | Word times of every English clip | `pairs/english_aligner/align_english.py` | `pair_manifests/inputs/english_words.jsonl.gz` (the aligner's output), `english_alignment.jsonl.gz` (with the take that was used) |
| 4 | Check the word times | `pairs/check_alignment.py` | 71,747 clips, no blocking problem |
| 5 | Place the English on the Hindi timeline: pair sets A, B, D | `pairs/build_pairs.py` | `pair_manifests/{A,B,D}/` |
| 6 | Turn the pairs into token grids | `finetuner_initial/main.py prepare_tracks` | `pair_manifests/token_grids/` |
| 7 | Format check and 50-step smoke test on the base checkpoint | `main.py check`, `main.py smoke` | `training_logs/runs/smoke_*` |
| 8 | Supervised trials: learning rate, then pair set | `main.py find_best --stage sft` | `training_logs/find_round1.log`, `find_round2.log`, `results_sft.csv` |
| 9 | Full supervised runs on pair sets B and A | `cluster_scripts/full_runs.sh` | `training_logs/full_sft_A.log`, `full_sft_B.log`, `runs/full_sft_A`, `runs/full_sft_B` |
| 10 | Score both on the validation clips | `cluster_scripts/score_runs.sh` | `training_logs/eval/full_sft_*_val*` |
| 11 | GRPO trials from supervised run A | `cluster_scripts/grpo_trials.sh` | `training_logs/grpo_trials.log`, `results_grpo.csv` |
| 12 | Full GRPO runs 1, 2 (both stopped early) and 3 (kept) | `cluster_scripts/grpo_full.sh`, `grpo_full2.sh`, `grpo_full3.sh` | `training_logs/grpo_full*.log`, `runs/full_grpo_lr2e-6`, `runs/full_grpo_lr1e-5_a0.1`, `runs/full_grpo` |
| 13 | Score GRPO run 3 on validation; choose the text sampling | `cluster_scripts/score_grpo.sh`, `score_decode.sh`, `score_decode2.sh`, `score_junk.sh` | `training_logs/eval/*_val*`, `eval/junk_*` |
| 14 | Score the base and four fine-tuned models on the test clips, once | `cluster_scripts/score_test.sh` | `training_logs/eval/*_test*`, `eval/score_test.log` |
| 15 | Build the container image with the final weights and run the organisers' check | `container/setup_image.sh` | `training_logs/container_check_final.log` |

## 2. Data and split

Only the Part A dataset is used: 19,916 records, 129.94 h of Hindi audio. `eval/make_split.py` (seed 0) holds
out **whole speakers**, so no voice of the validation or test clips is heard in training:

| Set | Records | Hours | Use |
|---|---|---|---|
| training | 18,973 | 124.6 | pairs; 18,968 are trained on (in 5 the English runs more than 15 s past the end of the Hindi, and the fine-tuner skips them) |
| validation | 438 | 3.59 | every choice: pair set, learning rate, GRPO settings, text sampling |
| test | 415 | 3.04 | scored once, after every choice was made; reported only |
| other records of held-out speakers | 90 | | under 10 s, so not scored; kept out of training |

`build_pairs.py --exclude eval/held_out.txt` leaves the 943 held-out records out of every pair set, and
`main.py prepare_tracks --part train` refuses a pair set that contains one.

## 3. The training pairs

**English speech.** The English reference translation of every sentence of every record (71,747 sentences) was
synthesised with Sarvam's Bulbul text-to-speech API, one clip per sentence:

| Setting | Value |
|---|---|
| model | `bulbul:v3` |
| speaker | `shubh` |
| language_code | `en-IN` |
| speech_sample_rate | 24000 |
| pace | 1.0 |
| temperature | 0.6 |

These settings are on every row of every pair manifest. `pair_manifests/inputs/bulbul_clips.jsonl.gz` has one
row per clip: record id, sentence number, the exact target text, the settings, the API request id, the time of
the request and the SHA-256 of the audio. The script is `pairs/bulbul/bulbul_tts.py`; its README has the
figures of the run and how pace and temperature were chosen. 76 clips that the aligner's transcript check heard
very differently from their text, or with extra speech, were synthesised again with the same text and settings
(`pairs/bulbul/resynth_tts.py`), 14 of them twice; the list holds the take that was used, a new take for 74
clips.

**English word times** (`pairs/english_aligner/`). Every clip was force-aligned to its own text with two CTC
models through torchaudio: `MMS_FA` (primary) and `WAV2VEC2_ASR_LARGE_LV60K_960H` (second opinion). Fusion rule:
the clip's median offset between the two models is removed; where they agree within 80 ms the word takes the
earlier start and the later end; where they disagree the primary's time is kept and the word is flagged, unless
the primary's spans over a run of disagreeing words hold at least 0.4 more silence (as a share of frames) than
the second model's, in which case the run takes the second model's times. Unlike the Part A aligner there is no
edge calibration. The output is one row per clip with a start and an end for every word
(`pair_manifests/inputs/english_alignment.jsonl.gz`). `pairs/check_alignment.py` verifies what the problem
statement asks: every clip has a row, its words are exactly the words of the synthesised text, and the times
are ordered, non-negative and inside the clip. Result on the full set: no blocking problem
(`training_logs/evidence/alignment_check.txt`).

**Placement on the Hindi timeline** (`pairs/build_pairs.py`, after section 3.2.1 of the Hibiki-Zero paper).
For each record the sentence clips are placed one after another on the timeline of the Hindi audio:

- English sentence *i* starts a delay after Hindi sentence *i* starts, drawn uniformly from a range in seconds,
  and never before the previous English sentence has ended;
- a silence of up to `pause_max` is inserted in the natural pause after a word ending in `,` `;` or `:`;
- if the sentence would end more than `max_end_lag` after its Hindi sentence, the inserted silences shrink;
  speech is never cut or sped up;
- the word times move with their clip, so they stay ordered and non-negative on the shared timeline.

The delay range is where we departed from the paper's rule (a delay proportional to the sentence length): we
measured the base checkpoint first. On the 438 validation clips it starts a sentence a median 3.9 s after the
Hindi sentence starts and finishes 2.5 s after the Hindi audio ends. Pair set A reproduces that timing, B is
one second earlier, D is one and a half seconds later:

| Pair set | `--delay-seconds` | `--pause-max` | `--max-end-lag` | English starts after its Hindi sentence starts (median) | English ends after the Hindi audio ends (median) |
|---|---|---|---|---|---|
| A | 3.0 4.5 | 0.5 | 6 | 3.99 s | 2.42 s |
| B | 2.0 3.5 | 0.5 | 6 | 2.99 s | 1.43 s |
| D | 4.5 6.0 | 0.5 | 8 | 5.49 s | 3.93 s |

Each set has 18,973 pairs and none skipped; `pair_manifests/<set>/build_info.json` has the settings and the
timing statistics. The validation records were built as pair sets of their own (`A_val`, `B_val`, `D_val`,
438 pairs each) with the same settings; they are used only for the dev loss and the quick scores printed
during training.

```bash
python pairs/check_alignment.py --pairs <bulbul_clips.jsonl> --alignment <english_alignment.jsonl> --out <report folder>
python pairs/build_pairs.py --manifest <dataset>/manifest.jsonl --pairs <bulbul_clips.jsonl> --alignment <english_alignment.jsonl> --bulbul-root <bulbul clips> --exclude eval/held_out.txt --seed 0 --delay-seconds 3.0 4.5 --pause-max 0.5 --max-end-lag 6 --out <pairs>/A
python pairs/build_pairs.py --manifest <dataset>/manifest.jsonl --pairs <bulbul_clips.jsonl> --alignment <english_alignment.jsonl> --bulbul-root <bulbul clips> --only eval/validation.txt --seed 0 --delay-seconds 3.0 4.5 --pause-max 0.5 --max-end-lag 6 --out <pairs>/A_val
```

The result depends only on the inputs, the settings and the seed: a second run writes the same files.

**Token grids** (`finetuner_initial/common/tracks.py`). One pair becomes one integer grid `[33, frames]` at
12.5 frames per second: row 0 the English text stream, rows 1 to 16 the Mimi codes of the English track, rows
17 to 32 the Mimi codes of the Hindi audio. The layout (where a word's token sits, the end-of-input marker, the
end token) was measured on the base checkpoint's own output and is tested by `main.py check`, which must find
the lowest loss at shift 0; `finetuner_initial/README.md` lists every convention.

```bash
python finetuner_initial/main.py prepare_tracks --name A --part train --tracks <pairs>/A --held-out eval/held_out.txt --hindi-audio <dataset> --hindi-manifest <dataset>/manifest.jsonl --work <work> --upstream <upstream>
python finetuner_initial/main.py prepare_tracks --name A --part dev --tracks <pairs>/A_val --hindi-audio <dataset> --hindi-manifest <dataset>/manifest.jsonl --work <work> --upstream <upstream>
```

`<upstream>` is the folder with the upstream `config.json`, Mimi weights and tokenizer. The grid manifest this
writes, `<work>/codes/A/train.jsonl`, is the file the training run reads; its SHA-256 is recorded in the run's
`run.json` and matches `pair_manifests/token_grids/A/train.jsonl.gz` once unpacked
(`pair_manifests/sha256_uncompressed.txt`).

The grid manifest carries two marks per record that training did **not** use (`"exclude": []` in the config:
every pair is trained on): `garbled`, 645 records with a sentence noted during the translation review as having
Hindi too unclear to judge the English against (given to `prepare_tracks` with `--cannot-judge`), and
`text_in_heldout`, 88 records whose English mostly also occurs in a held-out record. Built without
`--cannot-judge`, the token grids are the same and the manifest differs only in the first mark.

## 4. Stage 1: supervised fine-tuning

Loss, as in Kyutai's `moshi-finetune`: cross-entropy on the text stream (padding frames weighted 0.5) plus
cross-entropy on the 16 English codebooks (the first, semantic one weighted 100). Nothing is predicted for the
Hindi stream. Mimi is frozen; the text embeddings are neither trained nor exported.

| Setting | Value |
|---|---|
| method | LoRA, rank 128, scaling 2.0, on every linear layer of the model (297.3 M trained parameters) |
| optimiser | AdamW, betas (0.9, 0.95), weight decay 0.1, gradient clipping 1.0 |
| schedule | cosine with warm-up over the first 5 % of the steps |
| learning rate | 1e-4 |
| batch size | 16 clips, similar lengths batched together |
| steps | 2,000 (about 1.7 passes over the 18,968 pairs) |
| precision | bf16 autocast |
| seed | 0 |

`finetuner_initial/run_full/config.json` is the file the full runs used.

**Trials** (500 steps each; BLEU and lag read off the text stream on 64 validation clips; `results_sft.csv`):

| Trial | Pair set | Learning rate | BLEU | Lag (LAAL, s) |
|---|---|---|---|---|
| lr1e-6 | A | 1e-6 | 19.98 | 5.08 |
| lr3e-6 | A | 3e-6 | 32.48 | 4.73 |
| lr1e-5 | A | 1e-5 | 39.51 | 4.63 |
| lr3e-5 | A | 3e-5 | 41.19 | 4.86 |
| lr1e-4 | A | 1e-4 | 42.23 | 4.91 |
| B | B | 1e-4 | 39.70 | 3.75 |
| D | D | 1e-4 | 47.32 | 6.32 |

1e-4 was the best rate and its loss curve was still smooth. The pair sets trade quality for delay exactly as
built: D scores highest and is slowest, B is fastest and scores lowest. The trial score
(`BLEU - 2 x LAAL`) put D first, but D's model was 1.4 s slower than A's in the same trial and latency is scored, so
the full runs were made on A and B and the choice between them was left to the validation clips
(`"use_find_best": false` in the config).

**Full runs.** Training loss on A: 5.18 at step 1, 1.34 at step 2,000; dev loss 1.76 at step 200, 1.615 at
step 2,000 (`runs/full_sft_A/log.jsonl`, `eval.jsonl`). On the 438 validation clips (speech recognised with
Whisper, section 7):

| | base | supervised A | supervised B |
|---|---|---|---|
| BLEU | 29.16 | 40.66 | 36.36 |
| LAAL (s) | 4.19 | 3.50 | 2.45 |
| names kept (%) | 75.83 | 80.43 | 75.40 |
| amounts kept (%) | 84.65 | 95.05 | 88.12 |

A was taken forward: 4.3 BLEU above B and better on names and amounts, and still 0.7 s faster than the base.

```bash
python finetuner_initial/main.py find_best --stage sft --round 1 --work <work> --weights <base>/model.safetensors --upstream <upstream>
python finetuner_initial/main.py find_best --stage sft --round 2 --lr 1e-4 --work <work> --weights <base>/model.safetensors --upstream <upstream>
python finetuner_initial/main.py run_full --stage sft --work <work> --weights <base>/model.safetensors --upstream <upstream>
```

About 3.5 hours per full run on the H100, evaluations included; 31 GB of GPU memory.

## 5. Stage 2: GRPO

GRPO needs no audio targets. For each Hindi input the model samples 4 translations; each is scored from its
text stream against the reference English of the same record; the scores are normalised inside the group of 4
and used as advantages in a clipped policy-gradient update. Only our own records are used: the Hindi audio and
the reference English text.

| Setting | Value |
|---|---|
| start | the supervised run on pair set A, step 2,000 |
| method | LoRA, rank 128, scaling 2.0, on every linear layer |
| updates | 500; 8 inputs x 4 rollouts per update; old policy refreshed every 20 updates |
| learning rate | 1e-5; weight decay 0.1; gradient clipping 1.0; PPO clip 0.2; no KL term |
| reward | `(1 - alpha) x BLEU(prefix, reference of the prefix) + alpha x BLEU(whole)` at every 8th Hindi word, plus the whole-translation BLEU at the end; alpha 0.1 |
| loss weights | text stream 100, audio codebooks 1 |
| rollout sampling | temperature 0.8, top-k 250 (the base setting; never varied) |
| seed | 0 |

**Where our reward differs from the paper's.** All three differences are marked in
`finetuner_initial/common/grpo.py`:

- a last reward at the end of each rollout, so the words spoken after the last Hindi word get a signal;
- **the reference of a prefix is wider** (`"prefix_reference": "share"`). In the paper's reward the reference at
  time *t* is the English of the Hindi sentences that have *finished* by *t*. With our long spoken sentences
  that makes every word the model has already said for the *running* sentence count as wrong, so speaking
  early is hardly rewarded. We add to the reference the same share of the running sentence's English words as
  of its Hindi words heard by *t*;
- BLEU is a small built-in implementation (4-gram, add-one smoothing), and the batch is smaller than the
  paper's (8 x 4 against 32 x 4).


**Trials** (60 updates from supervised run A; 32 validation clips; `results_grpo.csv`):

| Trial | alpha | Learning rate | BLEU | LAAL (s) |
|---|---|---|---|---|
| alpha0.3 | 0.3 | 2e-6 | 52.36 | 4.95 |
| alpha0.5 | 0.5 | 2e-6 | 48.94 | 5.11 |
| alpha0.7 | 0.7 | 2e-6 | 51.09 | 4.88 |
| alpha0.5_lr1e-5 | 0.5 | 1e-5 | 52.91 | 5.54 |

On 32 clips the differences are within noise; the trials showed only that the update is stable at both rates.
None of them lowered the lag, and the one that moved (alpha 0.5 at 1e-5) raised it to 5.54 s. From run 2 on we
used **alpha 0.1**: a smaller weight on the whole-translation BLEU puts more of the reward on the prefix score,
the part that rewards speaking early, and the rewards are normalised inside each group of 4, so the whole-
translation term can dominate even at moderate alpha. The paper's main run uses alpha 0.4 and its ablation
sweeps 0.0 to 1.0, 0.1 included. 0.1 was not trialled on its own; run 2 was its test.

**Full runs.** The quick scores are text-stream BLEU and LAAL on 64 validation clips; supervised run A starts
at 48.1 / 4.96.

| Run | Learning rate | alpha | Prefix reference | Updates done | BLEU / LAAL at the last evaluation | Outcome |
|---|---|---|---|---|---|---|
| 1 | 2e-6 | 0.3 | finished sentences | 114 of 500 | 48.87 / 4.93 (update 100) | stopped: no movement in quality or lag |
| 2 | 1e-5 | 0.1 | finished sentences | 109 of 500 | 50.04 / 5.08 (update 100) | stopped: quality up, lag not down |
| 3 | 1e-5 | 0.1 | finished + heard share | 500 | 50.30 / 4.11 (update 500) | kept |

Run 3 is the submitted model: with the wider prefix reference the lag fell by 0.85 s while BLEU rose. It took
8 h 7 min with its evaluations (about 55 s per update, 26 GB of GPU memory).

```bash
python finetuner_initial/main.py find_best --stage grpo --work <work> --weights <base>/model.safetensors --upstream <upstream> --hindi-audio <dataset> --hindi-manifest <dataset>/manifest.jsonl
python finetuner_initial/main.py run_full --stage grpo --work <work> --weights <base>/model.safetensors --upstream <upstream> --hindi-audio <dataset> --hindi-manifest <dataset>/manifest.jsonl
```

`run_full` ends by exporting `<work>/runs/full_grpo/export/model.safetensors`: the base weights with the
adapters merged in. That file is the submitted `model.safetensors`.

## 6. The text sampling at inference

GRPO run 3 at the base sampling (0.8 / 250) wrote junk into the text stream of 28 of the 438 validation clips:
tokens of another script or a control token in the middle of an English sentence, which the audio then tries to
pronounce. Lowering the temperature and the top-k of the **text** stream removes most of it and raises the
scores; the audio sampling stays at 0.8 / 250. All on the 438 validation clips:

| Text temperature / top-k | BLEU | names kept (%) | amounts kept (%) | LAAL (s) | clips with junk |
|---|---|---|---|---|---|
| 0.8 / 250 (base setting) | 42.20 | 74.65 | 89.60 | 3.04 | 28 |
| 0.8 / 25 | 43.20 | 77.43 | 94.55 | 2.97 | 5 |
| 0.65 / 25 | 43.68 | 78.29 | 95.05 | 3.17 | 4 |
| 0.5 / 50 | 45.68 | 80.00 | 95.05 | 3.22 | 4 |
| **0.5 / 25** | 45.30 | 79.04 | 95.54 | 3.17 | 1 |

0.5 / 50 and 0.5 / 25 are tied on the scores; 0.5 / 25 was chosen for the fewest junk clips. The junk is random,
not tied to particular clips: generating the 38 clips that had junk in any run again with three other seeds at
0.5 / 25 gave 1 junk clip each time, a different clip each time (`training_logs/eval/junk_*`). It is reduced
about eightfold, not removed; `model_card.md` lists it as a known limit.

**Decoding seed.** Every score uses generation seed 42. To see how much the seed alone moves them, the final model
(0.5 / 25) was run again on all 438 validation clips with seeds 1 and 2 (`cluster_scripts/score_seeds.sh`;
`training_logs/eval/grpo3_t05k25_val_seed1`, `_seed2`). Speech, seeds 42 / 1 / 2: BLEU 45.30 / 45.58 / 45.49,
names 79.04 / 79.25 / 79.68 %, digit strings 74.21 / 73.68 / 74.21 %, LAAL 3.17 / 3.18 / 3.12 s, junk clips
1 / 1 / 2. The largest spread is BLEU 0.28 and LAAL 0.06 s, far below the differences between models; the BLEU
gap between 0.5 / 50 and 0.5 / 25 (0.38) is of that size, which is why the choice rests on the junk clips.

The setting lives in the config file, not in code: `configs/final_config.json` differs from the upstream
config only in `"temp_text": 0.5` and `"top_k_text": 25`.

## 7. Scoring

The packages are in `eval/requirements.txt` (faster-whisper 1.2.1, torch 2.9.1, moshi 0.2.13, hibiki-zero 0.0.4).

```bash
python eval/run_model.py --ids eval/test.txt --manifest <dataset>/manifest.jsonl --audio-root <dataset> --config-path <config.json> --tokenizer <upstream>/tokenizer_spm_48k_multi6_2.model --mimi-weight <upstream>/mimi-pytorch-e351c8d8@125.safetensors --model-weight <model.safetensors> --out <run folder>
python eval/transcribe_outputs.py --run <run folder>
python eval/score.py --run <run folder> --manifest <dataset>/manifest.jsonl --compare <base run folder>/scores.json
```

- `run_model.py` generates the English for a list of records the way the container does (same loader, same
  sampling from the config, seed 42) and writes the audio, the text stream and the word times.
- `transcribe_outputs.py` recognises the generated **audio** with faster-whisper large-v3. This model is used
  for scoring only; it is not part of the system.
- `score.py` compares with the reference English of the dataset: BLEU; how many names, acronyms, amounts,
  digit strings, other numbers, months and weekdays of the reference are found in the output; negations and
  questions kept; self-corrected values kept; and the lag (first word, last word, average lag, LAAL), each
  with a 95 % bootstrap range. `python eval/score.py --self-test` runs its 47 built-in checks.

Every score is reported twice: on the recognised speech (what a listener hears; recognition errors count
against the model) and on the model's own text stream. `model_card.md` has the full tables.

Names are scored as one pooled kind. Their split into persons, places, organisations, products and other names
on the test set is not a scoring run of its own: `names_split/extract_names.py` and `split_names.py` take
`score.py`'s found or not found for each name word of three saved test runs (base, supervised A, submitted) and
write `names_split/names_split.json`. The table is in `model_card.md`.

Two validation runs (`full_sft_A_val`, `full_sft_B_val`) were first scored with an earlier version of
`score.py`. Their folders keep that file as `scores.json` and hold the final scorer's result, computed from the
same saved outputs, as `scores_newscore.json` and `*_newscore.txt`. Every other run folder was scored with the
final scorer only, and every figure in this repository's documents comes from the final scorer.

## 8. The container

`container/README.md` describes the server and the build. The image was built on the cluster from
`nvidia/cuda:12.4.1-base-ubuntu22.04` with

```bash
MODEL_WEIGHT=/root/models/final/model.safetensors CONFIG=/root/models/final/config.json bash /root/code/container/setup_image.sh /root
```

and checked with the organisers' `container_check.py --sqsh`: health after 6.0 s, 3 of 3 sessions pass
(`training_logs/container_check_final.log`, `container_check_final_report.json`). Image SHA-256:
`6d3363ccd7e061ee4429eeda27b56149e1652083a1dca1ca287664100170dfa5`.

## 9. Running it again

With the dataset downloaded at its pinned revision, the base checkpoint, the upstream files and the Bulbul
clips, sections 3 to 7 in order reproduce the pair sets exactly and the training runs up to GPU
non-determinism (sampling in GRPO is seeded, but bf16 matrix products on a GPU are not bit-stable across
runs). `cluster_scripts/` holds each step as it was run, with the cluster's folder layout:

| On the cluster | In this repository |
|---|---|
| `~/code/build_pairs.py`, `check_alignment.py` | `pairs/` |
| `~/code/run_model.py`, `transcribe_outputs.py`, `score.py`, `text_audio_offset.py` | `eval/` |
| `~/code/container/` | `container/` |
| `~/finetuner_initial/` | `finetuner_initial/` |
| `~/pairdata/manifest.jsonl`, `held_out.txt`, `test.txt`; `~/validation.txt` | the dataset's `manifest.jsonl`; `eval/` |
| `~/models/sarvam-base/`, `~/models/hibiki-zero/` | the base checkpoint; the upstream config, codec and tokenizer |
| `/mnt/localssd/$USER/ft_work` | `--work` |
| `~/training_logs/` | `training_logs/` |

## 10. What was tried and not used

- **Pair set B** (English one second earlier): faster, but 4.3 BLEU lower on validation and worse on names and
  amounts. Reported on the test clips for the latency comparison.
- **Pair set D** (later English): 500-step trial only.
- **GRPO runs 1 and 2**: stopped early (section 5); their logs are kept.