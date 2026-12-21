# How to run the alignment pipeline

This guide takes you from a fresh copy of the code to a run on your own clips, and gives the recipes that rebuild
the two parts of the delivered dataset. How the pipeline works is in `docs/pipeline.md`.

## 1. What you need

| | |
|---|---|
| Python | 3.11 or 3.12 (built with 3.11.9; verified again on 3.12.6) |
| GPU | an NVIDIA GPU with CUDA; 8 GB is enough (tested on an RTX 4060 Laptop GPU). `--device cpu` runs without one, much slower, and has not been tried on a full run |
| ffmpeg | `ffmpeg` and `ffprobe` on PATH (tested with 8.0.1) |
| Hugging Face | an account, logged in, with the terms of three gated models accepted (step 2) |
| Disk | about 4 GB of models for the alignment, 4 GB more for punctuation, 9 GB more for the translator; a run needs about as much space again as its audio |

Tested set: Windows 11, torch 2.12.1+cu126, torchaudio 2.11.0+cu126, transformers 4.52.4, onnxruntime 1.26.0,
bitsandbytes 0.50.2, IndicTransToolkit 1.1.1.

## 2. Set up once

```bash
python -m venv .venv
.venv\Scripts\activate                 # Windows;  on Linux: source .venv/bin/activate
pip install -r ../requirements.txt     # one file for the whole code folder: the versions the dataset was made with
huggingface-cli login
```

`../requirements.txt` takes the CUDA 12.6 builds of torch and torchaudio; its first lines say how to pick another
CUDA version.

**Accept the terms of three gated models before the first run.** They are open-weight (MIT licence), but their
pages ask you to agree before the files can be downloaded. Without this the run stops with "Cannot access gated
repo". Log in on huggingface.co with the account you used for `huggingface-cli login`, open each page and click
**Agree and access repository**. Access is granted at once.

| Model page | Needed for | Without access |
|---|---|---|
| https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual | the transcript check, in every run | add `--asr-check hindi_w2v2` to use the older, weaker checker |
| https://huggingface.co/ai4bharat/Cadence | punctuating transcripts that come without English (`--english auto`) | give the transcripts ENGLISH lines and run `--english given`, or align only with `--english skip` |
| https://huggingface.co/ai4bharat/indictrans2-indic-en-1B | the fallback translator, loaded only when an English line is left in another script or misses a spoken fraction | |

The other models are not gated: the MMS forced aligner (it comes with torchaudio), the Hindi wav2vec2
`Harveenchadha/vakyansh-wav2vec2-hindi-him-4200` and `sarvamai/sarvam-translate`. Every model downloads by itself
on first use. The revisions are pinned in the code: Hindi wav2vec2 `@e2568c3`, IndicConformer `@2a77d30`, Cadence
`@dfe4b9f`, Sarvam-Translate `@e0a7a6b`, IndicTrans2 `@ac3daf0`. Each run records the models and versions it used
in `run_stats.json`.

**IndicTransToolkit** is not in `../requirements.txt`: it builds a small C extension, and a failed build would stop
the whole install (on Windows it needs the Microsoft C++ Build Tools). Install it as a second step with
`pip install indictranstoolkit==1.1.1`. Only the fallback translator needs it.

## 3. The input

```
<data>/audio/<id>.<wav|flac|mp3|mp4|m4a|ogg|...>     one audio file per clip
<data>/transcript/<id>.txt                            its transcript, under the same name
```

Both folders must exist; the importers of section 5 create them. `--data` names the folder (default `data`) and
`--out` the folder of the run (default `out/parta`). A WAV that is already mono 16-bit 24 kHz is passed through
byte for byte; anything else is converted.

The transcript is UTF-8, one sentence per line, and line i of every section is the same sentence:

```
speaker: spk-017
HINDI
जी नमस्ते, मैं सौरभ सेठी बोल रहा हूँ।
ट्रैकिंग नंबर ZW, 4281, 18308 है।
HINGLISH
Ji namaste, main Saurabh Sethi bol raha hoon.
Tracking number zed dablyoo, four two eight one, ...
ENGLISH
Hello, this is Saurabh Sethi.
The tracking number is ZW, 4281, 18308.
```

Only HINDI is required. Figures in the Hindi are turned into spoken words, and the aligner hears whether the
speaker said them in Hindi or in English. A clip with no usable speech gets the header line `speech: none` or
`speech: unintelligible`. The header keys are listed in `docs/pipeline.md`; an unknown key is an error, so a typo
cannot pass silently.

`--english` says where the English comes from:

- `given`: every transcript must have ENGLISH lines. A missing one stops the run before any model is loaded.
- `auto` (the default): a transcript with ENGLISH is used as it is. One without gets punctuation if its Hindi
  is still unsplit, then its English from `<data>/translation_archive.jsonl` if that file holds exactly these
  lines, else from Sarvam-Translate. All of it is written into the transcript file before alignment.
- `skip`: everything is aligned, and a clip without ENGLISH is held back as `missing_translation`.

The record's `translation_method` is the transcript's `translation_method` header line when it has one; the
pipeline writes "machine: ..." there for its own English. Given English without that line is recorded as
"human: ...".

## 4. Try it on three clips first

```bash
python main.py --data <data> --out out/test --limit 3
```

It prints four stages (import, English, align, validate) and exits with code 0 when every clip was processed and
every kept record validates. Look at `out/test/manifest.jsonl` (the records), `out/test/excluded.jsonl` (held
back, with reasons) and `out/test/review.csv`. The first run spends a few minutes downloading models.

## 5. Recipes for the delivered dataset

`../rebuild.py` runs recipes A and B as its `align-team` and `align-indic` stages.

### A. The team recordings

The dataset keeps the raw recordings in `sources/recordings/audio/` and their text in
`sources/recordings/transcripts.jsonl`: per record its id, source file and speaker, with the Hindi as spoken, the
same lines in Latin letters and the English, line for line. One step turns that into the pipeline's input, and
the records come out with their final id, speaker, source file and English:

```bash
python -m feeding_engine.import_transcripts <dataset>/sources/recordings/transcripts.jsonl --data <data>
python main.py --data <data> --out <out> --english given
```

`--limit 20` or `--ids rec-017319 rec-017320` on the import tries a few clips first. Any other set of clips with
transcripts can be fed the same way: a JSON-lines file with `id`, `source_file` and `hi` per clip (`hinglish`,
`en`, `speaker_id`, `title` optional) and `--root` naming the folder the `source_file` paths are relative to.

### B. The stitched IndicVoices/HiACC clips

The input is the stitched build: the folder `../indic_dataset_stitching/build.py` writes (`<work>/stitched` in a
`rebuild.py` run). Its clips come as Hindi words only, with no punctuation and no English. `archive/` holds the
transcripts of the delivered run with their sentences and English, so the rebuild needs neither the punctuation
model nor the translator:

```bash
python -m feeding_engine.import_stitched <stitched build> --data <data>      # the audio, and each clip's chunk list
python -m zipfile -e archive/transcripts_100h.zip <data>                      # the archived sentences and English
python main.py --data <data> --out <out> --english given --min-asr-similarity 0.80
```

0.80 is the transcript-check threshold used for these clips; the default is 0.90. Of the 18,519 clips, 17,318 are
kept and 1,201 held back: all 740 that are marked as having no usable speech, and 461 of the 17,779 with speech.
The alignment took about 7 hours on the laptop GPU, at 1.3 s per clip.

Without the archived transcripts, one command writes the punctuation and the English as well:

```bash
python main.py --data <data> --out <out> --english auto --min-asr-similarity 0.80 --resume
```

The translation takes about 8 to 9 hours for these clips on an 8 GB GPU. Set `HF_HUB_OFFLINE=1` once the model is
downloaded, or loading can stall on network checks.

The team checked both routes from a clean copy of the code, on 24 clips of the build (16 random, 4 with words on
the second aligner, 4 held back):

- **With the archived transcripts** the records are identical to the build's, English included.
- **Word times, sentences, flags and kept or held back** are identical on all 24 clips, byte for byte, on either
  route (1,176 word times, 72 sentences).
- **English written again with `--english auto`** is deterministic for a given set of clips: two runs gave the
  same 72 lines. It depends on which clips are translated together, because the model translates 8 lines at a
  time. Against the build's English, 62 of the 72 lines were identical and 10 differed in wording. The full
  translation run was not repeated. This is why the transcripts are archived.

### C. An upload folder from one or more runs

```bash
python -m generator.export --run <out> --to <folder>
python ../validate_part_a.py <folder>/manifest.jsonl
```

`export` copies only `manifest.jsonl` and the WAVs it names, counts hours as the union of source intervals, and
writes `<folder>_summary.json` and `<folder>_readable.json` (the records laid out for reading) next to the
folder. `--to` must be empty; `--replace` rebuilds an earlier export; `--run` takes several runs. The delivered
dataset was assembled by `../build_dataset` instead, which also gives the records their ids and brings in the
source audio.

## 6. What a run writes

| File in `<out>/` | What it is |
|---|---|
| `manifest.jsonl` | the records that passed every check |
| `excluded.jsonl` | records held back, each with its QA and the reasons in `excluded_for` |
| `review.csv` | where to listen in each clip: held-back clips, every spoken number, every place the checker heard something else (opens in a spreadsheet) |
| `qa.jsonl` | the QA of every clip: flags, transcript-check similarity, what the checker heard, aligner agreement |
| `textgrids/` | one Praat TextGrid per clip with the word times |
| `audio/` | the WAVs (mono, 16-bit, 24 kHz) |
| `run_stats.json` | settings, counts, model versions |

The reasons a clip is held back are in the flag table of `docs/pipeline.md`. The usual ones:

- `asr_mismatch`: the transcript does not match what the checker heard. Listen, and if the transcript is wrong
  fix the Hindi line and the ENGLISH line to match, then run again with `--reuse-audio`.
- `translation_issues`: an English line failed a number check. Fix the ENGLISH line and delete the header line.

## 7. Steps that work on a finished run

Each is `python -m feeding_engine.<name>`; `--help` lists the options.

| Step | What it does |
|---|---|
| `english --data <data>` | reports which clips have English and which do not, without running anything |
| `prepare_text --data <data>` | punctuation and translation on their own: `--skip-translation`, `--skip-punctuation`, `--retranslate`, `--recheck` (the current checks on English already written, no model), `--fallback` (IndicTrans2 for lines left in another script or missing a spoken fraction) |
| `use_archived_english --data <data> --model <name>` | switches the transcripts to another translation kept in `<data>/translation_archive.jsonl`, no model |
| `attach_english --data <data> --run <out>` | puts English written after a `--english skip` run into its finished records, without aligning again |
| `reflag --run <out> --min-asr-similarity <t>` | decides the transcript check again from the stored similarities; seconds, no model |
| `refuse --run <out> --data <data>` | fuses the word times again from the stored aligner spans after a change of the fusion rules; `--dry-run` shows what would change |
| `import_batches <folders or zips>` | imports recording batches as the speakers sent them (recordings plus one script file); `main.py --import` does the same before a run. Used while the recordings were collected; the rebuild uses recipe A |

The delivered run of the stitched clips was made in steps with these: aligned with `--english skip`, the English
added with `attach_english`, the word times brought up to the final fusion rules with `refuse`, and the threshold
set with `reflag`. Recipe B gives the same records in one pass.

## 8. Good to know

- **Stopped runs.** Start the same command again with `--resume`: clips already in the `--out` folder are skipped.
- **A run without `--resume` rewrites the record files of its `--out` folder.** To try a few clips, give them
  their own folder (`python main.py --ids <id> <id> --out out/try`). `--reuse-audio` keeps the WAVs already
  converted in that folder.
- **One GPU job at a time.** Two models on an 8 GB card run out of memory.
- **Long runs on a laptop.** Set sleep to Never while plugged in; a run does not survive standby. Long team
  recordings take about 6 s per clip.
- **Hindi in the console.** If Windows prints `UnicodeEncodeError`, set `PYTHONUTF8=1` in the shell first.
- **Word times by ear.** Open `<out>/textgrids/<id>.TextGrid` with the WAV in Praat.
- **Every option.** `python main.py --help`, and `--help` on every `python -m ...` step.
