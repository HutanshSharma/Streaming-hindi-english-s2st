# Part A data pipeline

> **Public copy:** the archives, the corrections file and the organisers' validator named here are not included. See [NOT_INCLUDED.md](../NOT_INCLUDED.md).

This folder holds every program that produced `dataset/manifest.jsonl` and the audio it names, in the order
they ran. Each stage has its own README with the details; this file is the map and says how to run everything.

| Stage | Folder | What it makes |
|---|---|---|
| 1 | `script_generator/` | the recording scripts the team's speakers read: 3,600 scripts, each with its Hindi, Hinglish and English lines, dealt into 60 batches of 60 |
| 2 | `indic_dataset_stitching/` | one-speaker clips of at most 60 s stitched from IndicVoices Hindi and HiACC chunks, mono 16-bit 24 kHz, with the corpus's verbatim Hindi |
| 3 | `alignment_pipeline/` | for every clip: WAV conversion, word-level alignment, sentence times, transcript check, punctuation and English; one manifest per source. The stitched clips come in with the corpus text, the team recordings with `sources/recordings/transcripts.jsonl` |
| 4 | `audit/` | the team's manual translation audit, applied to the IndicVoices/HiACC manifest |
| 5 | `build_dataset/` | the two manifests merged under the record ids, the source audio and its text placed inside the dataset, the large folders split for Hugging Face |
| 6 | `final_english/` | the final English review made after the mid-term, applied to the merged manifest: the English of 46,918 sentences and the `translation_method` of 17,902 records |
| | `rebuild.py` | runs the stages in order against the delivered dataset and compares the result with it |
| | `validate_part_a.py` | the organisers' format validator, unchanged |

## What the dataset is made of

| Source | Records | Hours (unique) | Source audio in the repository |
|---|---|---|---|
| IndicVoices Hindi (ai4bharat/IndicVoices, CC BY 4.0, revision c96f9088) | 17,020 | 96.19 | `sources/indicvoices/audio/`, the 35,873 chunks the records name, with their verbatim text in `sources/indicvoices/transcripts.jsonl` (the corpus is gated on Hugging Face) |
| HiACC adult (CC BY 4.0) | 298 | 1.26 | `sources/hiacc/audio/`, 994 files, with their text in `sources/hiacc/transcripts.jsonl` |
| team recordings (scripted read speech by consenting speakers) | 2,598 | 32.48 | `sources/recordings/audio/`, the raw phone recordings, with the speaker and what was said (Hindi, Hinglish, English) in `sources/recordings/transcripts.jsonl` |
| **total** | **19,916** | **129.94** | |

Nothing in the dataset or in this code links a record to a recording session.

**Manual work can contain human error.** Three parts of the dataset were corrected by hand: the Hindi and
English of the team recordings, the English of 1,939 sentences of the stitched clips (`audit/`), and, after the
mid-term, the English of the whole dataset (`final_english/`). The pipeline's checks catch a transcript that does
not match the audio and a translation that loses a number, but a person can still mistype a word or misjudge a
translation, and such an error stays in the dataset until someone finds it.

**What changed since the mid-term.** Only stage 6 is new. The audio, the Hindi transcripts, the word times and
the sentence times are those of the mid-term dataset; the English and `translation_method` are the ones stage 6
writes. `final_english/README.md` says what was reviewed and how, and names the closed model that was used.

## Set up once

One environment runs everything here:

```bash
python -m venv .venv
```

Activate it with `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on Linux, then install the
one requirements file of the whole folder:

```bash
pip install -r requirements.txt
```

- `ffmpeg` and `ffprobe` must be on PATH.
- `requirements.txt` pins the versions the dataset was made with and takes the CUDA 12.6 builds of torch. Its
  comments say how to change that, and name one optional package (`indictranstoolkit`) that is installed with a
  second command. Section C needs it when the pipeline has to write the English.
- The stages were built with Python 3.10 (stitching) and 3.11 (alignment), and the rebuild was verified on 3.12.
- The script generator, the audit and the build scripts use the standard library only, except
  `build_dataset/convert_recordings.py`.

Anything that runs the aligner (sections B and C) also needs a GPU and a Hugging Face login
(`huggingface-cli login`), with the terms of the gated models accepted on their pages. They are open-weight; the
pages only ask for agreement, and access is granted at once. Without it the run stops with "Cannot access gated
repo".

| Model page | Needed for |
|---|---|
| https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual | the transcript check: every run of the aligner |
| https://huggingface.co/ai4bharat/Cadence | punctuation, only when a transcript comes without English |
| https://huggingface.co/ai4bharat/indictrans2-indic-en-1B | the fallback translator, only when a transcript comes without English |

## Three ways to run it

| | What it does | Needs | Time |
|---|---|---|---|
| **A** | rebuilds the delivered dataset with the archived alignment and compares it | CPU | under 20 minutes on a laptop |
| **B** | rebuilds the delivered dataset from the start: stitching, then the aligner on every clip | GPU | about 11 hours on an 8 GB laptop GPU |
| **C** | runs the pipeline on your own audio and transcripts, with or without English | GPU | 1 to 6 s per clip, about 2 s more per clip when it writes the English |

A and B need the delivered dataset on disk: the Hugging Face repository with `manifest.jsonl`, `audio/` and
`sources/`. The repository's address and the commit hash are in `dataset/hf_links.txt`. `<repository>` below is
the part of the address after `datasets/`, in the form `owner/name`, and the repository is private, so log in
with the access token first (`huggingface-cli login`):

```bash
huggingface-cli download <repository> --repo-type dataset --revision <commit hash> --local-dir <dataset>
```

Every command in this file is written on one line and can be pasted as it is, with the parts in `<...>`
replaced. A line that starts with `#` is a comment.

## A. The quick rebuild, with the archived alignment

```bash
python rebuild.py --dataset <dataset> --work <folder>
```

It runs four stages:

1. **stitch**: re-renders the stitched clips from `sources/indicvoices/audio/` and `sources/hiacc/audio/` with the
   archived specs (stage 2, byte-identical WAVs);
2. **team-wav**: converts the raw team recordings in `sources/recordings/audio/` to the dataset's WAV format;
3. **assemble**: runs stages 4, 5 and 6 on stage 3's two archived manifests. The aligner is not run in this
   route: the word times and sentence times come from `build_dataset/archive/`. The manifest as it was before
   stage 6 is kept as `<folder>/final_english/manifest_before.jsonl`;
4. **compare**: checks `<folder>/merged` against the delivered dataset: `manifest.jsonl` and the three
   `sources/*/transcripts.jsonl` byte for byte, and the WAVs of 200 sampled records. It exits with an error if
   anything differs.

## B. The full rebuild: stitching and the aligner again

```bash
python rebuild.py --dataset <dataset> --work <folder> --stages stitch align-indic align-team assemble compare
```

It runs stage 3 on a GPU and does not take its archived output:

1. **stitch**: as in A;
2. **align-indic**: imports the re-rendered clips, takes their sentences and English from
   `alignment_pipeline/archive/transcripts_100h.zip`, and aligns all 18,519 (about 7 hours);
3. **align-team**: feeds the 2,598 team recordings to the pipeline from `sources/recordings/transcripts.jsonl`,
   converts them and aligns them (about 4 hours);
4. **assemble** and **compare**: as in A, on the pipeline's fresh manifests.

The times are estimates from the per-clip times of the original runs. Both alignment stages run with
`--english given`, so only the transcript checker's model has to be accepted; the punctuation model and the
translators are not loaded.

The stitching in A and B starts from the chunks the dataset carries. Choosing the chunks again from the full
corpora (the IndicVoices shards and the HiACC zip) is a separate, longer route: see
`indic_dataset_stitching/README.md`, "The original build from the corpora".

## The arguments of rebuild.py

| Argument | Required | Meaning |
|---|---|---|
| `--dataset <folder>` | yes | the delivered dataset as downloaded: the folder that holds `manifest.jsonl`, `audio/` and `sources/`. It is only read |
| `--work <folder>` | yes | a new or empty folder for every result. The rebuilt dataset is `<folder>/merged`; the stitched clips are in `<folder>/stitched`, the converted team WAVs in `<folder>/team_wav`, the aligner's runs in `<folder>/pipe` |
| `--stages <names>` | no | which stages to run, separated by spaces: `stitch`, `team-wav`, `align-indic`, `align-team`, `assemble`, `compare`. They always run in this order. Default: `stitch team-wav assemble compare` (route A) |
| `--mode link` or `copy` | no | how audio is placed in `<folder>/merged`. `link` (the default) makes hard links, which cost no disk space but need `<folder>` on the same drive as the dataset. `copy` works anywhere |
| `--dry-run` | no | prints every command the chosen stages would run, and runs nothing |
| `--python-stitch <python>`, `--python-pipeline <python>` | no | another Python interpreter for stage 2 or stage 3. By default every stage uses the one that runs `rebuild.py` |

`assemble` takes the aligner's manifests from `<folder>/pipe` when `align-indic` and `align-team` have run there,
and the archived ones otherwise. The stitch stage also keeps the chunks it takes from the dataset in
`indic_dataset_stitching/work/`.

## C. Your own audio with transcripts

Run these from inside `alignment_pipeline/`. There are two steps: put the input where the pipeline reads it,
then run `main.py`. The first step depends on how your transcripts are stored.

| Your transcripts are | Step 1 | Step 2 |
|---|---|---|
| **Format 1**: one text file per clip | no command: put the files in `<data>/audio/` and `<data>/transcript/` (C.1) | `python main.py` (C.3 or C.4) |
| **Format 2**: one JSON-lines file for all the clips | `python -m feeding_engine.import_transcripts`, which writes `<data>/audio/` and `<data>/transcript/` for you (C.2) | the same `python main.py` (C.3 or C.4) |

The commands at a glance:

```bash
# Format 1, the transcripts have English
python main.py --data <data> --out <out> --english given --corpus "<name>"
# Format 1, the transcripts have no English
python main.py --data <data> --out <out> --english auto --corpus "<name>"

# Format 2: the importer runs first
python -m feeding_engine.import_transcripts <clips.jsonl> --root <folder> --data <data> --corpus "<name>" --translation-method "<how the English was made>"
# Format 2, the rows have "en"
python main.py --data <data> --out <out> --english given
# Format 2, the rows have no "en"
python main.py --data <data> --out <out> --english auto
```

### C.1 Format 1: one transcript file per clip

Put one audio file and one transcript per clip into a folder, under the same name. There is no import command
for this format:

```
<data>/audio/<id>.wav            any format ffmpeg reads; a mono 16-bit 24 kHz WAV is used as it is
<data>/transcript/<id>.txt       UTF-8
```

A transcript with English:

```
speaker: spk-017
HINDI
जी नमस्ते, मैं सौरभ सेठी बोल रहा हूँ।
ट्रैकिंग नंबर ज़ेड डब्ल्यू, चार दो आठ एक, एक आठ तीन शून्य आठ है।
ENGLISH
Hello, this is Saurabh Sethi.
The tracking number is ZW, 4281, 18308.
```

A transcript without English is the same file without the `ENGLISH` section. The rules:

- One sentence per line, and the ENGLISH section has one line for each HINDI line, in the same order.
- The Hindi is in Devanagari, English words included. Numbers can be words or figures; figures are written out as
  the speaker said them. Latin letters are accepted only as codes read letter by letter (`ZW`).
- A sentence without final punctuation gets a danda.
- `speaker:` is optional. Without it the record has no `speaker_id`, unless `--speaker-map` gives one.
- `translation_method: <how the English was made>` is another optional line above `HINDI`. Without it a record
  with given English carries "human: reference translation written with the script".
- A clip longer than 60 s is held back.

With this format nothing has to be run before `main.py`: go to C.3 (with English) or C.4 (without).

### C.2 Format 2: one JSON-lines file for all the clips

The file has one row per clip, with the text as lists of sentences. A row without `"en"` is a clip without
English:

```
{"id": "clip-001", "source_file": "audio/clip-001.wav", "speaker_id": "spk-017", "hi": ["...", "..."], "en": ["...", "..."]}
```

The `hi` and `en` lists follow the same rules as the lines of format 1. Run the importer first:

```bash
python -m feeding_engine.import_transcripts <clips.jsonl> --root <folder> --data <data> --corpus "<name of your corpus>" --translation-method "<how the English was made>"
```

It copies each audio file to `<data>/audio/<id>.<extension>` and writes its transcript as
`<data>/transcript/<id>.txt`, in the layout of format 1. After it, go to C.3 (with English) or C.4 (without),
with the same `<data>`.

| Argument | Meaning |
|---|---|
| `<clips.jsonl>` | one row per clip. `id`, `source_file` and `hi` (a list of sentences) are required; `en` (as many lines as `hi`), `hinglish`, `speaker_id` and `title` are optional |
| `--root <folder>` | the folder the `source_file` paths are relative to |
| `--data <data>` | where the pipeline's input is written (`<data>/audio`, `<data>/transcript`) |
| `--corpus "<name>"` | what the records carry in `source.corpus`. Without it they carry the name of the team's recordings |
| `--translation-method "<text>"` | what the records carry in `translation_method` when the row has `en`. Without it they carry the wording of the team's recordings |
| `--ids <id> ...`, `--limit <n>` | only these clips, or only the first n |

### C.3 Run it when the transcripts have English

```bash
python main.py --data <data> --out <out> --english given --corpus "<name of your corpus>"
```

`<data>` is the folder of C.1, or the one the importer of C.2 wrote. Every transcript must have its ENGLISH
section; if one is missing the run stops before any model is loaded and lists the clips. No punctuation or
translation model is used. With format 2 the importer has already written the corpus name, so `--corpus` can be
left out.

### C.4 Run it when the transcripts have no English

```bash
python main.py --data <data> --out <out> --english auto --corpus "<name of your corpus>"
```

Before aligning, the pipeline completes each transcript that has no ENGLISH section, and writes the result into
the transcript file:

1. **Punctuation** (Cadence). The Hindi is split into sentences again: the marks already there are kept, the
   model adds its own, and a sentence of more than 40 words is split at its commas. No word changes, but the
   lines can come out differently from yours. To keep your lines exactly as they are, add the header line
   `punctuation: given` to the transcript.
2. **Translation** (Sarvam-Translate, open weights, run locally in 4-bit), one English line per Hindi sentence,
   each checked for its numbers. A line that fails is translated again; if it still fails the clip is held back
   as `translation_issues`.

This route needs the Cadence terms accepted as well, and it downloads about 13 GB more of models. The fallback
translator is loaded only when an English line is left in another script or misses a spoken fraction; it needs
the third gated model and `pip install indictranstoolkit==1.1.1`, so set both up before a long run. A
transcript that already has English is left as it is, so a folder can mix both kinds.

To get the word times only, with no English at all:

```bash
python main.py --data <data> --out <out> --english skip
```

Every clip is aligned and checked. A clip without English is not written to `manifest.jsonl`, because a record
needs its English: its record, word times included, is in `<out>/excluded.jsonl` with the reason
`missing_translation`, and its word times are also in `<out>/textgrids/`.

`python -m feeding_engine.english --data <data>` reports which transcripts have English and which do not, without
running anything.

### C.5 The arguments of main.py

| Argument | Default | Meaning |
|---|---|---|
| `--data <folder>` | `data` | the folder that holds `audio/` and `transcript/` |
| `--out <folder>` | `out/parta` | where the run writes its results |
| `--english given`, `auto` or `skip` | `auto` | where the English comes from (C.3 and C.4) |
| `--corpus "<name>"` | the team recordings' name | `source.corpus` of the records whose transcript has no `corpus:` header line |
| `--speaker-map <csv>` | `data/speakers.csv` | a file of `clip id,speaker id` lines, for transcripts without a `speaker:` line |
| `--ids <id> ...` | all | only these clips |
| `--limit <n>` | all | stop after n clips; `--limit 3` is a quick first test |
| `--device cuda` or `cpu` | `cuda` | `cpu` works without a GPU but is much slower and has not been tried on a full run |
| `--asr-check indic_conformer` or `hindi_w2v2` | `indic_conformer` | the model that checks each transcript against the audio. `hindi_w2v2` is older and weaker but not gated |
| `--min-asr-similarity <0 to 1>` | 0.90 (0.85 for `hindi_w2v2`) | a clip whose transcript matches what the checker heard less than this is held back as `asr_mismatch` |
| `--resume` | off | continue an interrupted run: clips already in `<out>` are skipped |
| `--reuse-audio` | off | keep the WAVs already converted in `<out>/audio` |
| `--no-validate`, `--no-textgrids` | off | skip the final validation pass, or do not write TextGrids |

`python main.py --help` lists the remaining ones (aligner tolerances and paddings), which the dataset was made
with at their defaults.

### C.6 What comes out

```
<out>/manifest.jsonl      the records that passed every check, in the problem statement's format
<out>/audio/<id>.wav      mono 16-bit 24 kHz
<out>/excluded.jsonl      the clips held back, each with its record and the reasons
<out>/review.csv          where to listen in each clip
<out>/qa.jsonl, <out>/textgrids/, <out>/run_stats.json
```

The run ends with its own validation and exits with code 0 when every clip was processed and every kept record
validates. The organisers' validator runs on the result with
`python ../validate_part_a.py <out>/manifest.jsonl`. A held-back clip is not lost: its record is in
`excluded.jsonl`, and `alignment_pipeline/docs/pipeline.md` lists every reason and what to do about it.

## What a rebuild reads besides the source audio

| Archive | What it holds | Read by |
|---|---|---|
| `indic_dataset_stitching/archive/full_115/` | the plan, the gate measurements and the spec of every stitched clip | stage 2 |
| `alignment_pipeline/archive/` | the punctuated Hindi sentences and the machine English of every stitched clip | stage 3, stitched clips |
| `sources/recordings/transcripts.jsonl` in the dataset | the team recordings' Hindi and English, corrected by hand to what was said | stage 3, team recordings |
| `audit/decisions.json` | the manual corrections of the machine English | stage 4 |
| `final_english/corrections.jsonl` | the English of the final review, for every sentence it changed | stage 6 |
| `build_dataset/archive/` | stage 3's two manifests as the pipeline wrote them, word times included | stage 5, only in route A |

## The same steps by hand

These are the commands `rebuild.py` runs, in order. The block changes folder as it goes, so give `<dataset>` and
`<work>` as full paths. On Windows, run `set PYTHONUTF8=1` first, as `rebuild.py` does for every stage.

```bash
# 2. the stitched clips, from the dataset's own sources
cd indic_dataset_stitching
python fetch.py --from-dataset <dataset>
python build.py <work>/stitched/dataset <work>/stitched --from-specs
# 3. alignment (GPU), or skip it and use build_dataset/archive/*.jsonl below
cd ../alignment_pipeline
python -m feeding_engine.import_stitched <work>/stitched --data <work>/pipe/indic
python -m zipfile -e archive/transcripts_100h.zip <work>/pipe/indic
python main.py --data <work>/pipe/indic --out <work>/pipe/out_indic --english given --min-asr-similarity 0.80
python -m feeding_engine.import_transcripts <dataset>/sources/recordings/transcripts.jsonl --root <dataset> --data <work>/pipe/team
python main.py --data <work>/pipe/team --out <work>/pipe/out_team --english given
cd ../build_dataset
# (only when stage 3 was skipped) the team WAVs the pipeline would have written
python convert_recordings.py --recordings <dataset>/sources/recordings/audio --pipeline ../alignment_pipeline --out <work>/team_wav
# 4. the manual audit of the IndicVoices/HiACC translations
python ../audit/apply_audit.py --manifest <indic manifest> --decisions ../audit/decisions.json --dataset indic_and_hiacc --out <work>/audit/manifest_indic.jsonl
# 5. declare the manual review; merge both manifests under the record ids
python stamp_translation_method.py --manifest <work>/audit/manifest_indic.jsonl --decisions ../audit/decisions.json --wording "reviewed and corrected manually" --out <work>/audit/manifest_indic_stamped.jsonl
python merge_dataset.py --out <work>/merged --source indic <work>/audit/manifest_indic_stamped.jsonl <work>/stitched/dataset --source team <team manifest> <team audio root>
#    the source audio and its text into the dataset, the large folders split
python finalize_sources.py --dataset <work>/merged --corpus "team recordings" --from <dataset>/sources/recordings/audio --to sources/recordings/audio
python finalize_sources.py --dataset <work>/merged --corpus HiACC --from <dataset>/sources/hiacc/audio --to sources/hiacc/audio --flatten --search
python finalize_sources.py --dataset <work>/merged --corpus IndicVoices --from <dataset>/sources/indicvoices/audio --to sources/indicvoices/audio --flatten --search
python write_source_text.py --dataset <work>/merged --stitched <work>/stitched --recordings-transcripts <dataset>/sources/recordings/transcripts.jsonl
python shard_layout.py --dataset <work>/merged
# 6. the final English review, on the finished manifest
python ../final_english/apply_final_english.py --manifest <work>/merged/manifest.jsonl --corrections ../final_english/corrections.jsonl --out <work>/merged/manifest.jsonl --keep-before <work>/final_english/manifest_before.jsonl
#    the organisers' validator
python ../validate_part_a.py <work>/merged/manifest.jsonl
```

`<indic manifest>` and `<team manifest>` are `<work>/pipe/out_indic/manifest.jsonl` and
`<work>/pipe/out_team/manifest.jsonl` when stage 3 ran (with `<work>/pipe/out_team` as the team audio root), or
`archive/indic_pipeline_output.jsonl` and `archive/team_pipeline_output.jsonl` (with `<work>/team_wav`).

`merge_dataset.py` and `finalize_sources.py` copy the audio. Adding `--mode link` to those four commands makes
hard links instead, as `rebuild.py` does, which needs `<work>` on the same drive as the dataset.

## Notes on the stages

1. `script_generator/` wrote the scripts the team's speakers read. Its output is rebuilt byte for byte by the two
   commands in its README. What was actually said, corrected by hand after recording, is the `hi` and `en` text
   of `sources/recordings/transcripts.jsonl`, and that is what the pipeline uses.
2. `indic_dataset_stitching/`: the steps that first made the stitched set from the full corpora (plan, fetch,
   gate, build, QC) are in its README. The rebuild re-renders the delivered clips from the archived specs.
3. `alignment_pipeline/`: `HOW_TO_RUN.md` has the setup in more detail and the tools that work on a finished
   run; `docs/pipeline.md` explains every stage and every reason a clip is held back.

