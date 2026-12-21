# Indic stitching: stitched Hindi speech clips from IndicVoices and HiACC

This folder builds the stitched audio of Part A from two openly licensed corpora:

- **IndicVoices** (Hindi, CC BY 4.0);
- **HiACC** (adult part, CC BY 4.0).

The two corpora come as short chunks: single sentences or phrases. This code joins chunks that belong together into clips of up to 60 seconds that still make sense as speech. It only joins **consecutive chunks of the same recording and the same speaker**, in their original order. So a clip is one continuous stretch of what that person said, with short natural pauses at the joins.

Each clip comes with its verbatim Hindi transcript, which is the corpus's own text for the chunks it contains. For HiACC, whose transcripts write the English words in Latin letters, those words are written in Devanagari.

## The published build

| | |
|---|---|
| clips | 18,519, from 1,998 speakers |
| unique audio | 100.28 h by the problem statement's rule (union of source intervals); 101.88 h of WAV |
| joins | 20,038 |

| Category | Clips | Hours of WAV |
|---|---|---|
| phone (one side of a phone conversation) | 4,129 | 21.5 |
| domain (banking, business, legal, government talk) | 2,875 | 20.7 |
| scripts (payment and government-service commands) | 4,823 | 19.0 |
| general (other extempore speech) | 2,449 | 17.0 |
| roleplay (cab and food-delivery prompts) | 1,707 | 11.2 |
| review (product reviews) | 1,479 | 10.3 |
| HiACC code-mixed | 317 | 1.4 |
| unintelligible | 557 | 0.3 |
| no speech | 183 | 0.3 |

The first plan was 115 h. The target was lowered to about 100 h so that no check had to be loosened to reach a
number. `qc.py` passes every one of its checks on this build: every clip is one speaker, every join has its pause,
there are no clicks at the joins and no duplicate clips, and the metadata agrees with the audio. The clips were
also checked by ear on the 100-clip listening page that `qc.py` writes.

The alignment stage (`../alignment_pipeline`) kept 17,318 of these clips and held 1,201 back; the delivered dataset
contains the kept ones.

## Rebuilding the delivered clips from the dataset itself (no corpora)

This is the route to use, and the one `../rebuild.py` runs. It needs only the environment of `../requirements.txt`
(one file for the whole code folder) and the delivered dataset, which carries every source chunk its records use
under `sources/indicvoices/audio/` and `sources/hiacc/audio/`. From those, the clips are re-rendered without the
corpora, the planning step or any model:

```bash
python fetch.py --from-dataset <dataset folder>      # work/chunks from sources/, keyed as the plan names them
python build.py <out>/dataset <out> --from-specs     # re-render every clip of archive/full_115/specs.jsonl whose chunks are present
```

`--from-specs` uses the same `render()` and the same per-clip seeds as the original build, so each WAV is
byte-identical to the delivered one. Only the
clips whose chunks are all in the dataset come out: every clip the alignment stage kept, plus 30 it held back whose
chunks happen to be there; the other 1,171 held-back clips need the corpora (the original build, below). The output has
the same layout (`dataset/audio/<category>/<id>.wav`, `hi_text/`, `metadata/`), so `alignment_pipeline`'s
`import_stitched` reads it unchanged.

## The published build's record (archive/)

The files in `archive/full_115/` come from the run that made the published clips:

| File | What it is |
|---|---|
| `plan.json` | The chunks chosen. Planning depended on what had been downloaded at that point; that state is saved in `already_downloaded.json`, so `plan.py` run again makes the same choice. |
| `already_downloaded.json` | That download state, which `plan.py` reads. |
| `gate.jsonl` | Speech and speaker measurements for all 95,819 planned chunks. |
| `gate_summary.json` | Same-speaker and different-speaker score spreads, used to set the speaker threshold. |
| `specs.jsonl` | How each of the 18,519 clips was assembled. `build.py --from-specs` re-renders the clips from it, and `qc.py` uses it for its rebuild check. |

`archive/iv_row_groups.reference.json` is the row-group layout of the IndicVoices shards the build used; step 0
below checks downloaded shards against it.

With this record in place, a rebuild from the downloaded corpora needs only a CPU and gave byte-identical clips. Since then `build.py` gained `--from-specs` and `fetch.py` gained
`--from-dataset`; the from-corpora steps below have not been run again after those edits. Running `plan.py` or
`gate.py` again replaces the archived file; the gate's numbers may then differ slightly between GPUs.

## The original build from the corpora, step by step

This is how the stitched clips were first made. It runs in the same environment, `../requirements.txt`, and
needs the two corpora:

- **IndicVoices Hindi train shards** downloaded locally: the `train-*.parquet` files, with audio. Use the revision named in `config.py` (`IV_CORPUS`).
- **The HiACC corpus zip.**

Tell the code where the data is with environment variables:

```bash
export ENGINE_IV_MOUNT=<shards folder>     # the folder with train-00000-of-00082.parquet ... train-00081-of-00082.parquet
export ENGINE_HIACC_ZIP=<HiACC zip>        # the HiACC corpus zip
```

Optionally, `ENGINE_IV_META` can point to metadata-only copies of the shards, which makes planning faster. It defaults to `ENGINE_IV_MOUNT`.

Steps 1 and 3 are already done, since their results are archived, so only steps 0, 2, 4 and 5 remain.

| Step | Command | What it does |
|---|---|---|
| 0 | `python prepare_inputs.py` | Reads the row-group layout of the shards and copies the HiACC metadata out of the zip into `archive/`. It also checks that your shards match the layout the published build used, so a different IndicVoices revision is caught before any work starts. |
| 1 | `python plan.py` (already done) | Chooses chunks from metadata only (see "How chunks are chosen" below) and writes `archive/full_115/plan.json`. |
| 2 | `python fetch.py` | Copies only the planned chunks out of the shards and the zip into `work/chunks/`. |
| 3 | `python gate.py` (already done) | Measures every chunk with the only two models used: Silero VAD (speech) and SpeechBrain ECAPA (speaker). Results go to `archive/full_115/gate.jsonl`. The ECAPA model downloads from Hugging Face on first use; nothing else uses the network. |
| 3b | `python tests/speaker_stitch_control.py 5000` | Optional. Slips chunks from other speakers into real stretches and reports how many the one-speaker check catches. |
| 4 | `python build.py <out>/dataset <out>` | Turns the plan and the gate results into finished clips. It uses no model and no network. |
| 5 | `python qc.py <out>/dataset <out> validator/validate_part_a.py --rebuild 300` | Reopens the finished WAVs and checks them independently. It also rebuilds 300 clips from their specs and compares them, and writes `qa/QC_REPORT.md`. Exit code 0 means every hard check passed. |

## How chunks are chosen (plan.py)

Chunks are rejected on their metadata when any of these apply:

- the corpus flagged them (for example echo, low volume, wrong language or persistent chatter);
- they are shorter than 0.3 s;
- their speaking rate is implausible for the transcript;
- their transcript is empty, or has Latin letters, digits or a bracketed tag (none occurred in the published build).

A chunk whose transcript has an `<unintelligible>` tag is kept out of the normal categories; a small quota of such
chunks is taken separately.

A **run** is the longest stretch of consecutive chunks from one recording side and one speaker in which every chunk passed. Runs are then picked per category:

- scripts, roleplay, review, domain, phone, general;
- HiACC code-switched speech;
- small quotas of `<unintelligible>` and no-speech audio.

Each category has an hour quota, set in `config.py`. Abundant categories are ranked toward content that is hard for speech models: digit strings, money, banking words, dates, self-corrections, negations, conditions, questions and code-mixing. A cap on seconds per speaker keeps a few talkative speakers from dominating.

## What makes a clip (gate.py, rules.py, build.py)

- **Speech present:** speech level, SNR, VAD share, clipping and edge energy are measured for every chunk.
- **One speaker throughout:** each chunk's ECAPA embedding must stay close to the run's (similarity of at least 0.60).
- **A run is split instead of joined** wherever either side of a join looks cut in mid-speech, the speech level or the background noise jumps, or the audio bandwidth changes, so a clip never sounds like a change of room. Shorter clips are accepted in exchange for safer audio.
- **Joins:** a pause of 150–400 ms with a 5–10 ms fade. Silence at the edges of a join is trimmed to 0.3 s; the start and end of a clip keep their natural silence.
- **Length:** each clip aims at 50–59 s and never exceeds 60 s. A HiACC clip must still be Hindi-led: at least 25 % Hindi words.
- **Format:** mono, 16-bit, 24 kHz WAV.

Every random choice is seeded: where a run is cut into clips by the run, and how a clip is rendered (its pauses and
fades) by the clip ID. So the same plan and gate results always give byte-identical clips. Every threshold lives in
`config.py`.

## Output

```
output/
├── dataset/                      the stitched clips, input of the alignment stage
│   ├── manifest_audio_only.jsonl
│   └── audio/<category>/<id>.wav
├── metadata/clip_metadata.jsonl  full record per clip (sources, chunk times, speaker, transcript)
├── transcripts/ and hi_text/     the Hindi text per clip
├── clips_index.csv
└── qa/                           per-clip checks and rejected chunks; after qc.py also QC_REPORT.md and a 100-clip listening page
```

## Layout

```
config.py                     every constant that affects the output: quotas, thresholds, seeds
prepare_inputs.py             step 0: the shards' row-group layout and the HiACC metadata
plan.py                       step 1: chooses chunks from metadata
fetch.py                      step 2: brings the planned chunks into work/chunks, from the corpora or from a dataset
gate.py                       step 3: measures every chunk (speech, speaker)
rules.py                      the accept and reject rules, shared by gate.py and build.py
build.py                      step 4: cuts the runs into clips and renders them, or re-renders them from specs
qc.py                         step 5: checks the finished clips independently
annotate.py                   marks stutters, fillers and repeats in a transcript for the review files; never changes hi_text
hiacc_text.py                 reads the HiACC transcripts and writes their English words in Devanagari
hiacc_translit_lexicon.json   the word list hiacc_text.py transliterates with
validator/                    the organisers' format validator, which qc.py runs
archive/                      the published build's record (above)
tests/                        dry_run.py, speaker_stitch_control.py, test_annotate.py, test_qc_faults.py
```

## Notes

- **Test mode:** `ENGINE_TEST=1` runs a small sample on audio that is already in `work/chunks/`, to check the setup before the long run.
- **`tests/dry_run.py`** reports what `build.py` would produce from the current plan and gate results, without writing any audio.
- **`tests/test_qc_faults.py`** corrupts a copy of a built dataset on purpose and confirms that `qc.py` catches each fault; **`tests/test_annotate.py`** checks the tagging of `annotate.py`.
