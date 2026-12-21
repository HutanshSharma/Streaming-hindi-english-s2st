# finetuner_initial

Fine-tunes the base checkpoint on our Hindi to English pairs: supervised fine-tuning (SFT) on the Bulbul pairs,
then GRPO (reinforcement learning on the model's own translations). `../TRAINING.md` says what was run with it,
in which order and with which results; this file describes the code.

```
main.py            the one entry point
find_best/         short trial runs that choose the settings      grid.json, run.py, and the result tables of our trials
run_full/          the full runs                                   config.json (the settings that were used), run.py
common/            what both share
  tracks.py          token grids from a pair set built by ../pairs/build_pairs.py
  pairs.py           reads the grids, batches them; the text-stream rules
  model.py           loads the checkpoint, LoRA / full fine-tuning, the loss, export
  sft.py             the supervised training loop
  grpo.py            the GRPO loop (rollouts, rewards, clipped update)
  evaluate.py        dev loss, generation, quick scores from the text stream
  check.py           the format check
  smoke.py           the 50-step smoke test
  reload.py          reloads a saved checkpoint with moshi's own loader
  report.py          the graphs of the trial runs (one HTML page)
variants.json      delay rules for `prepare`, which builds pairs from single clips; not used for the submitted model
```

## Environment

Python 3.10 or 3.11, then:

```
pip install torch==2.9.1            # the build for your CUDA
pip install moshi==0.2.13 hibiki-zero==0.0.4
```

**Paths are arguments, none is fixed in the code.** They go before or after the command:

| Argument | Meaning |
|---|---|
| `--work` | where token grids, runs and exports go (default: `work/` inside this folder) |
| `--weights` | the base checkpoint, `model.safetensors` |
| `--upstream` | the folder with the upstream `config.json`, the tokenizer and the Mimi weights |
| `--hindi-manifest`, `--hindi-audio` | the Part A `manifest.jsonl` and the folder its `audio` paths start from |

**Nothing is downloaded.** `main.py` sets `HF_HUB_OFFLINE=1` unless it is already set, every model file is read
from the paths above, and no access token is read, written or logged.

`python main.py --toy <command>` runs any command with a tiny random model on a few pairs: it tests the code
path in a minute and learns nothing. Every run resumes when started again.

## Order of work

| # | Command | What it does |
|---|---|---|
| 1 | `python main.py prepare_tracks --name A --part train --tracks <pairs>/A --held-out <held_out.txt> ...` | Turns a pair set into token grids: the Hindi and the English track through Mimi, plus the text stream. Resumable. `--part train` refuses a pair set that holds any record of `held_out.txt` |
| 2 | `python main.py prepare_tracks --name A --part dev --tracks <pairs>/A_val ...` | The same for the validation records, built as a pair set of their own with the same settings |
| 3 | `python main.py check --variant A` | **Format check.** Must print `OK` twice before any training |
| 4 | `python main.py smoke` | **Smoke test.** 50 training steps on 20 pairs with the loss printed at every step; saves the adapter and the full checkpoint, reloads both with moshi's loader and compares their loss with the trained model's. Must end with `SMOKE TEST PASSED` |
| 5 | `python main.py find_best --stage sft --round 1` | Trials of 500 steps: the learning rate. Prints a table, writes `find_best/best_sft.json` and `results_sft.csv` |
| 6 | `python main.py find_best --stage sft --round 2 --lr <chosen>` | Trials of 500 steps on the other pair sets at that learning rate |
| 7 | `python main.py report --stage sft` | One HTML page: loss curves, dev loss, BLEU and latency per trial |
| 8 | `python main.py run_full --stage sft` | The full supervised run (2,000 steps), then the export |
| 9 | `python main.py find_best --stage grpo` | Short GRPO trials: alpha and the learning rate |
| 10 | `python main.py run_full --stage grpo` | The full GRPO run (500 updates) from the supervised run, then the export |

`run_full` takes the best-scoring trial by itself when `"use_find_best"` is true in `run_full/config.json`. Ours
is false: the config holds the settings that were chosen after scoring on the validation clips (see
`../TRAINING.md`).

How to read the trial runs:

- Two rounds, not every learning rate with every pair set: the two barely interact.
- A short run favours a high learning rate. Prefer the highest rate whose loss curve is still smooth.
- Trials on different pair sets have different targets, so their losses cannot be compared. Compare them on
  what the model generates: BLEU against latency.
- The quick scores are read off the text stream on 64 dev clips. Differences under about 1 BLEU or 0.2 s are
  noise; the reported scores come from `../eval/` (speech recognition on the generated audio).

## What a pair is

One record = one grid `[33, frames]`, one column per 80 ms:

- row 0: the text stream;
- rows 1 to 16: the English audio (Mimi codebooks), what the model must say;
- rows 17 to 32: the Hindi audio, what it hears.

The loss is moshi-finetune's: cross-entropy on the text (padding frames weighted 0.5) plus cross-entropy on
the 16 English codebooks (the first, semantic one weighted 100). Nothing is predicted for the Hindi.

A pair whose English runs more than 15 s past the end of the Hindi is skipped (5 of the 18,973 pairs of set A).

The grid manifest (`<work>/codes/<set>/train.jsonl`) lists for every pair the record id, the target text of
every sentence, the Bulbul settings, the placement settings and the word times; its SHA-256 goes into the run's
`run.json`. Two marks in it, `garbled` (given with `--cannot-judge`: records with a sentence noted in the
translation review as having Hindi too unclear to judge the English against) and `text_in_heldout` (records
whose English mostly also occurs in a held-out record), can be listed under `"exclude"` in a config to leave
those records out. Both configs have `"exclude": []`: every pair is trained on.

## Conventions

A pair must look like what the base model already produces, or training fights the model. These were
measured on the base model's own outputs (12 clips, 803 words):

| Convention | Measured | In the code |
|---|---|---|
| The frame before a word | `EPAD` (0) in 611 of 611 cases where that frame was free; no marker when the previous word's tokens run up to it (192 cases) | `pairs.text_stream` |
| Where a word's first token sits | the frame its audio starts in: floor(start x 12.5) (median offset +0.25 frame, forced alignment of 778 words) | `pairs.text_stream` |
| A word of several tokens | consecutive frames; punctuation is its own token after the word | tokenizer |
| End of the text stream | one `EOS` (2), about 7 frames after the last word's audio ends, never before 2 frames after the Hindi's end frame | `EOS_GAP`, `EOS_AFTER_INPUT` |
| Hindi against English | grid frame s holds Hindi frame s-1; frame 0 holds the second warm-up silence frame | `HINDI_SHIFT`, read from the library's generation step and confirmed by the format check |
| End of the Hindi | all 16 Hindi codebooks = 2048 at frame ceil(duration x 12.5), then encoded silence | `Pairs.hindi_row` |
| EOS embedding | the inference loader replaces the text EOS embedding by the PAD one; training does the same in memory and never trains or exports embeddings | `model.load_lm` |

Every other text frame holds the padding token (3). Positions after the end token, and the padding of shorter
grids in a batch, are -1, which the loss ignores.

`python main.py check` tests the two that matter most on the real model by shifting them: the loss must be
lowest at shift 0. A third check, on the base model's own output for the 438 validation clips: its first
audible sound comes a median 0.00 s after its first text token (0.05 s before to 0.07 s after, within one
80 ms frame), so the text tokens need no shift (`eval/text_audio_offset.py --run <run folder>`).

## Settings

`find_best/grid.json` and `run_full/config.json` hold every number.

- **`variant`**: the pair set (`A`, `B`, `D`).
- **`method`**: `lora` (rank 128, scaling 2.0, adapters on every linear layer of the model: `lora_on: "all"`,
  moshi-finetune's set-up) or `full` (every weight except the embeddings; about 50 GB of GPU memory; not run).
  `lora_on: "temporal"` or `"temporal+depth"` limits the adapters to the main (and depth) transformer; such an
  adapter file cannot be loaded by the library's LoRA loader, only its export can.
- **`accumulate`**: splits a batch into this many pieces when memory is short (same result, slower).
- GRPO **`alpha`**: the weight of the whole-translation score in the reward; lower favours speaking earlier.
- GRPO **`prefix_reference`**: `"finished"` (the paper's reward) or `"share"` (ours; see below).
- GRPO **`entity_weight`**: above 0 it mixes "names and numbers of the reference found in the output" into the
  reward. Our addition, off (0.0) in every run.

## What a run leaves behind

`<work>/runs/<name>/`: `run.json` (settings, the pairs manifest and its SHA-256, base checkpoint, GPU),
`log.jsonl` (one line per step: the loss, its parts per stream, learning rate, gradient norm, speed, memory),
`eval.jsonl` (dev loss and quick scores), and the checkpoint in two forms:

- `ckpt/step_N.safetensors`: the LoRA adapter (only `lora_A` / `lora_B`; rank, scaling and `lora_on` in the
  file's metadata). The library loads it on top of the base file:
  `loaders.get_moshi_lm(base, lm_kwargs=config + {"lora": True, "lora_rank": 128, "lora_scaling": 2.0}, lora_weights=file, fuse_lora=True)`.
- `export/model.safetensors`: the full checkpoint with the adapters merged in, same tensor names, shapes and
  dtypes as the base file. The library loads it exactly like the base checkpoint; this is the file the serving
  container and `../eval/run_model.py` use.

`python main.py reload --checkpoint <either file>` loads one with that loader and prints its loss on dev pairs.

## GRPO, and where it differs from the paper

As in Hibiki-Zero (arXiv 2602.11072): 4 sampled translations per input, BLEU process rewards read off the
text stream at every 8th Hindi word, rewards normalised inside the group, PPO clipping 0.2, text weighted 100
against the audio codebooks, no KL term, the old policy refreshed every 20 updates. Differences, all marked in
`common/grpo.py`:

- a last reward at the end of each rollout, so the words spoken after the last Hindi word get a signal;
- the reference of a prefix. `"finished"`: the English of the Hindi sentences that have ended by that frame,
  as in the paper. `"share"`: those sentences plus the same share of the running sentence's English words as of
  its Hindi words heard so far. With `"finished"`, words already said for the running sentence count as wrong,
  so speaking earlier is hardly rewarded; `"share"` rewards it. The submitted model was trained with `"share"`;
- 8 inputs x 4 rollouts and 500 updates (the paper: 32 x 4, 2,000 updates, 120 s sequences);
- BLEU is a small built-in implementation (4-gram, add-one smoothing), not sacrebleu;
- the learning rate (1e-5 for LoRA): the paper's 2e-7 is for the full model.

GRPO learns from scores, not from audio targets, so it uses no English audio at all: only the Hindi audio and
the reference English text of our own records.

## What was verified

- **The format check on the base checkpoint**: lowest loss at shift 0 for both the Hindi alignment and the text
  placement.
- **The smoke test on the base checkpoint**: the loss falls, and the exported checkpoint and the adapter, each
  reloaded with moshi's own loader, give the trained model's dev loss.
- **Export**: 408 tensors with the same names, shapes and dtypes as the base file; embedding rows untouched.
- **Every command end to end with `--toy`** before the first real run.
- **On the H100**: both trial rounds, two full supervised runs, the GRPO trials and three GRPO runs; logs in
  `../training_logs/`.
