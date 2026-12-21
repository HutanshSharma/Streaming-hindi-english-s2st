# Stage 5: from the pipeline's manifests to the delivered dataset

> **Public copy:** the archived manifests are not included. See [NOT_INCLUDED.md](../../NOT_INCLUDED.md).

The alignment pipeline (stage 3) writes one manifest per source: the stitched IndicVoices/HiACC clips under the
stitching's clip ids, and the team recordings under their record ids. This folder turns those into the single
dataset that is uploaded: sequential record ids, the WAVs under `audio/`, the source audio and its text inside the
dataset, and folders small enough for Hugging Face.

## The scripts, in the order they run

| Script | What it does |
|---|---|
| `convert_recordings.py` | Needed only when stage 3 is not run. It converts the raw team recordings in `sources/recordings/audio/` (mp4, m4a, mp3, ogg, mpeg) to mono 16-bit 24 kHz WAV, one WAV per recording, and writes a conversion log. It calls the pipeline's own converter (`alignment_pipeline/preprocessor/audio.py`), so the WAVs are the ones the pipeline would have written |
| `stamp_translation_method.py` | On the records with an English correction in the audit's `decisions.json`, it replaces the pipeline's "not reviewed" at the end of `translation_method` with the given wording. It runs on the audited manifest, before the merge |
| `merge_dataset.py` | Merges the manifests, in the order given, into one dataset folder. Every record gets the next id (`rec-000001`, `rec-000002`, ...) and its WAV is copied or hard-linked into `audio/` under that id; nothing else in a record changes. The stitched clips get `rec-000001` to `rec-017318`. The team records already carry `rec-017319` to `rec-019916` and receive the same ids; the run stops if one would not |
| `finalize_sources.py` | Run once per corpus. It brings the source audio of that corpus into `<dataset>/sources/<corpus>/audio/` and, where a record still names a file by its corpus name, rewrites `source_file` to point there |
| `write_source_text.py` | Writes the source text next to the source audio. For HiACC and IndicVoices it writes `transcripts.jsonl` from the stitched build's metadata, with one row per source file the records name. For the team recordings it copies `sources/recordings/transcripts.jsonl` and checks every row against its record: id, source file, speaker, number of sentences and English |
| `shard_layout.py` | Splits the folders with more than 10,000 files (`audio/` and `sources/indicvoices/audio/`) into subfolders `000`, `001`, ... of 1,000 files, sorted by name, and rewrites the paths in `manifest.jsonl` and the `transcripts.jsonl` files. Hugging Face refuses larger folders. The result depends only on the file names, and a second run changes nothing |

The manifest this stage writes is the mid-term dataset's. The final English review (stage 6,
`../final_english`) is applied to it next, and the organisers' validator (`../validate_part_a.py`) runs last.
The exact commands are in `../README.md`, and `../rebuild.py` runs them: `convert_recordings.py` is its
`team-wav` stage, and the rest, after the audit (stage 4) and with stage 6 at the end, is its `assemble` stage.

Every script uses the standard library only, except `convert_recordings.py`, whose converter needs soundfile,
soxr, numpy and ffmpeg.

## The source text in the dataset

| File | One row per | Fields |
|---|---|---|
| `sources/recordings/transcripts.jsonl` | team record (2,598) | `id`, `source_file` (the raw recording), `speaker_id`, `title` (the script's subject), and the text as lists of lines: `hi`, `hinglish`, `en` |
| `sources/hiacc/transcripts.jsonl` | HiACC file (994) | `file`, `source_file` (its path in the dataset), `split`, `text` (the Devanagari text the stitching used), `text_source` (the corpus's own text, which writes the English words in Latin letters), `duration` |
| `sources/indicvoices/transcripts.jsonl` | IndicVoices chunk (35,873) | `file`, `source_file`, `text`, `speaker_id`, `recording`, `channel`, `chunk`, `duration`, `task`, `scenario`, and the corpus's speaker fields (`gender`, `age_group`, `area`, `district`, `state`) |

The team recordings' file is the team's archived transcript and an input of the pipeline, not an output of this
stage. Its text starts from the recording script (`../script_generator`), whose English lines were written and
checked by hand by the team and do not come from a model. After recording, the team listened to the clips and
corrected both the `hi` lines and the `en` lines by hand to what the speaker actually said. So each `en` line
is the translation of its `hi` line as spoken, with one `en` line for each `hi` line in all 2,598 records.
`translation_method` declares the English as scripted and checked manually, with no machine translation. The
`hinglish` lines are the same text in Latin letters (one record has none).

The `en` lines of this file are the English as it was at the mid-term. In the final review (stage 6) 2,103 of
these sentences, in 1,122 records, were corrected in the manifest; the file itself was left as it is, because it
is the pipeline's input.

In 82 records the `hi` lines write a booking number or a phone number as letters and figures, as the script
does. The pipeline writes it in the manifest as the words the speaker said, so the manifest's Hindi has no
figures. In 12 more records the only difference from the manifest is a stray space.

The alignment pipeline reads this file directly (`alignment_pipeline/feeding_engine/import_transcripts.py`). So the
team records come out of stage 3 with their final id, speaker, source file and English, and this stage only
appends them after the stitched clips.

## The archived manifests (archive/)

- `indic_pipeline_output.jsonl`: stage 3's manifest for the stitched IndicVoices/HiACC clips, 17,318 records,
  exactly as the pipeline wrote it. It is the input of the audit (stage 4).
- `team_pipeline_output.jsonl`: stage 3's manifest for the team recordings, 2,598 records. The Hindi, the word
  times and the sentence times are as the original run measured them. That run was made under other ids and
  with the pipeline's translator. The ids, speaker ids, source paths, English and `translation_method` in this
  file are the ones the pipeline writes when it is fed from `sources/recordings/transcripts.jsonl`, which is how
  the `align-team` stage of `../rebuild.py` runs it.

They are kept so that the dataset can be rebuilt and compared on a CPU, without running the aligner. The two
alignment stages of `../rebuild.py` (`align-indic`, `align-team`) run stage 3 itself; the assembly then takes
their manifests and not these.

## Properties of the delivered dataset

- Recordings the pipeline held back (transcript check, or no usable speech) are not in the dataset, and their raw
  files are not in `sources/recordings/audio/`: it holds 2,598 files, one per team record.
- The team recordings have 55 speakers. Their ids run from `spk-001` to `spk-056`, and `spk-028` is not used.
  The ids and the raw recordings' file names carry no information about a recording session. Nothing in the dataset or in this code links a record to one.
- The team records (`rec-017319` onward) are in the order of `sources/recordings/transcripts.jsonl`, which mixes
  the speakers: 6 of the 2,597 neighbouring pairs share a speaker. The IndicVoices/HiACC records keep the
  pipeline's order.
