# Stage 3: the alignment pipeline

The pipeline takes Hindi audio with its transcript and writes one dataset record per clip:

- a mono 16-bit 24 kHz WAV;
- the verbatim Hindi transcript, split into sentences;
- the English translation of each sentence;
- the start and end time of every Hindi word.

It made both parts of the delivered dataset: the stitched IndicVoices/HiACC clips (17,318 kept of 18,519, 97.46 h
of unique audio) and the team recordings (2,598 records). The package versions are in `../requirements.txt` and
the model revisions are pinned in the code.

## Run it

```bash
pip install -r ../requirements.txt     # one file for the whole code folder; ffmpeg and ffprobe on PATH
huggingface-cli login                  # once
python main.py --data <data> --out <out>
```

The input is one audio file and one transcript file per clip, matched by name:

```
<data>/audio/<id>.<any audio format>
<data>/transcript/<id>.txt      HINDI (required), HINGLISH and ENGLISH sections, one sentence per line
```

Three of the models are gated: open-weight, but their pages ask you to agree to their terms before the first
download. Open each one while logged in and click "Agree and access repository":

- https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual (the transcript check, every run)
- https://huggingface.co/ai4bharat/Cadence (punctuation of transcripts that come without English)
- https://huggingface.co/ai4bharat/indictrans2-indic-en-1B (the fallback translator)

`--english` says where the English of the records comes from:

- `given`: every transcript must carry it, as the team recordings do; a missing one stops the run;
- `auto` (the default): a transcript without English gets punctuation (Cadence) and a translation
  (Sarvam-Translate, open weights, run locally in 4-bit) before alignment;
- `skip`: everything is aligned, and a clip without English is held back as `missing_translation`.

## What a run writes

In `<out>/`:

- `manifest.jsonl`: the records that passed every check;
- `excluded.jsonl`: the clips held back, with the reasons;
- `review.csv`: where to listen in each clip (held-back clips, every spoken number, every place the checker heard
  something other than the transcript);
- `qa.jsonl` and `textgrids/`: the full review material;
- `audio/`: the converted WAVs;
- `run_stats.json`: settings, counts, model versions.

## Layout

| Folder | Role |
|---|---|
| `feeding_engine/` | finds the inputs, drives every clip through the stages; the importers |
| `preprocessor/` | audio conversion, transcript reading, numbers to words, punctuation, translation |
| `wordalignment/` | two CTC aligners, their fusion, the digit-reading choice, the transcript checker |
| `generator/` | manifest records, QA flags, validation, TextGrids, output files |
| `archive/` | the transcripts and machine translations of the stitched clips (see `archive/README.md`) |

`main.py` runs the whole pipeline.

## Read next

- [HOW_TO_RUN.md](HOW_TO_RUN.md): setting up a machine, the transcript format, and the recipes that rebuild the
  two parts of the delivered dataset.
- [docs/pipeline.md](docs/pipeline.md): how each stage works, every QA flag, the output files, and a map of every
  module.

The measurement tooling (benchmark harness, hand-marking kit, scoring) is not part of this submission.
