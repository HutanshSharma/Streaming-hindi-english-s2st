# How the pipeline works

The pipeline turns recordings of Hindi speech and their transcripts into dataset records. Each clip becomes one
JSON line holding the audio path, the verbatim Hindi transcript split into sentences, the English translation of
each sentence, and the start and end time of every Hindi word.

This page covers what happens, in what order, and what each step hands to the next. How to run it is in
`../HOW_TO_RUN.md`.

## 1. The big picture

```mermaid
flowchart TD
    subgraph IN["Input (&lt;data&gt;/)"]
        A["audio/&lt;id&gt;.*<br/>any format ffmpeg reads"]
        T["transcript/&lt;id&gt;.txt<br/>HINDI · HINGLISH · ENGLISH"]
    end
    subgraph FE["feeding_engine/"]
        D["ingest: pair files by id"]
    end
    subgraph PP["preprocessor/"]
        P1["audio: decode, mono, 24 kHz WAV<br/>+ 16 kHz copy in memory"]
        P2["transcript + numbers:<br/>Hindi lines, figures as words"]
    end
    subgraph WA["wordalignment/"]
        W1["posteriors of both models<br/>(MMS, Hindi wav2vec2)"]
        W2["digit reading:<br/>English or Hindi names?"]
        W3["CTC Viterbi alignment<br/>per model"]
        W4["fusion: one time per word"]
    end
    subgraph GE["generator/"]
        G1["record: sentences + hi_words"]
        G2["QA flags + validation"]
        G3["writers + TextGrids"]
    end
    subgraph OUT["Output (&lt;out&gt;/)"]
        O1["manifest.jsonl"]
        O2["excluded.jsonl"]
        O3["qa.jsonl · review.csv · run_stats.json"]
        O4["audio/&lt;id&gt;.wav · textgrids/"]
    end
    A --> D
    T --> D
    D --> P1
    D --> P2
    P1 --> W1
    W1 --> W2
    P2 --> W2
    W2 --> W3
    W1 --> W3
    W3 --> W4
    W4 --> G1
    P2 --> G1
    G1 --> G2
    G2 --> G3
    G3 --> O1
    G3 --> O2
    G3 --> O3
    P1 --> O4
    G3 --> O4
```

| Stage | Code | Takes | Gives |
|---|---|---|---|
| English (optional) | `feeding_engine/english.py`, `prepare_text.py` | transcripts without ENGLISH | punctuated sentences and English lines, written into the transcript files |
| 0. Ingest | `feeding_engine/ingest.py` | `<data>/audio/`, `<data>/transcript/` | list of `(id, audio path, transcript path)` |
| 1. Preprocess | `preprocessor/` | one recording, one transcript file | 24 kHz WAV on disk, 16 kHz samples in memory, Hindi sentences |
| 2. Align | `wordalignment/` | 16 kHz samples, Hindi words | one `(start, end)` per word, per-word flags, what the checker ASR heard |
| 3. Generate | `generator/` | everything above | manifest record, QA record, TextGrid |
| Driver | `feeding_engine/engine.py`, `main.py` | settings | runs 1–3 for every clip, writes the output files |

## 2. Input

### 2.1 Layout

```
<data>/
  audio/hp-0408.mp4          the recording (wav, flac, mp3, mp4, m4a, ogg, opus, … anything ffmpeg reads)
  transcript/hp-0408.txt     what was said, same name
```

A clip is an audio file and a transcript file with the same name. Unpaired files, or an id with two audio files,
are listed as warnings and skipped.

### 2.2 Transcript file

```
title: A wardrobe ordered and still not delivered        <- optional header lines
speaker: spk-017

HINDI
जी नमस्ते, मैं सौरभ सेठी बोल रहा हूँ सिल्वर ओक अपार्टमेंट्स से, चौबीस मई को ऑर्डर दिया था।
ट्रैकिंग नंबर ZW, 4281, 18308 है …
HINGLISH                                                  <- optional
Ji namaste, main Saurabh Sethi bol raha hoon …
ENGLISH                                                   <- optional, but needed for the manifest
Hello, this is Saurabh Sethi from Silver Oak Apartments; …
```

- **One sentence per line.** Line *i* of every section is the same sentence.
- **No section headers at all:** the whole file is read as Hindi lines.
- **Header keys:** `title`, `speaker`, `corpus` (default: team recordings), `source_file` (default: the audio
  path), `translation_method`, `origin` (informational), `speech`, and three the pipeline writes itself:
  `punctuation`, `translation_issues`, `translation_unclear`. An unknown key stops the clip, so a typo cannot
  pass silently.
- **`speech: none` or `speech: unintelligible`** marks a clip without transcribable speech. It has no Hindi
  lines, its record has empty `sentences` and `hi_words`, and it is held back (`speech_none`,
  `speech_unintelligible`).
- **Stitched clips** (written by `feeding_engine/import_stitched.py`) add a `SEGMENTS` section: one line per
  source piece, `clip start, clip end, words | source file, start, end`. Each piece's words are aligned inside
  that piece, so no word lands in a stitched pause, and the record's `source` becomes the list of pieces (one
  piece: a plain object). Their WAVs are already mono 16-bit 24 kHz and are passed through byte for byte.

### 2.3 Where the English comes from

`main.py --english` chooses: `given`, `auto` or `skip` (see `../HOW_TO_RUN.md`, section 3). With `auto`, the
transcripts without ENGLISH are completed before alignment by `feeding_engine/prepare_text.py`, which writes into
the transcript file itself:

- **Punctuation** (Cadence). The words are split into punctuated sentences, one per HINDI line. No word changes.
  A sentence of more than 40 words is split at its commas.
- **Translation** (Sarvam-Translate, 4-bit). The model gets the whole clip with its sentences numbered, so each
  English line belongs to one Hindi sentence. In its copy of the Hindi, spoken letter codes are capitals
  ("ज़ेड वी" → "Z V") and spoken digit strings and amounts are figures (`preprocessor/model_input.py`); the figures
  come back as English words.
- **Checks**, per sentence: it is English and not empty; every spoken digit string is there digit for digit;
  every number of ten or more in the Hindi is among the numbers of the English; a लाख or करोड़ amount still says
  "lakh" or "crore"; the length is plausible.
- **Retry.** A line that fails a check is translated again alone with beam search, and the version with fewer
  issues is kept.
- **Fallback** (IndicTrans2). A line that still holds letters of another script ("Khसरा"), or that does not say a
  spoken fraction of the Hindi (सवा दस 10:15, साढ़े दस 10:30, पौने नौ 8:45, डेढ़ 1½), is translated by IndicTrans2.
  Its line is kept only if it has plain letters and fewer issues.
- **What still fails** leaves a `translation_issues:` header line. The clip is held back until a person has fixed
  the ENGLISH line and deleted the header line.

The `punctuation:` and `translation_method:` header lines name the models. Flagged sentences are listed in
`<data>/prepare_text_report.jsonl`, and every model output is kept in `<data>/translation_archive.jsonl`.

With `--english skip` a clip without ENGLISH is still aligned, and its record is held in `excluded.jsonl` as
`missing_translation`. `python -m feeding_engine.attach_english` puts English written later into the finished
records; the word and sentence times stay as measured.

### 2.4 Importers

These write the layout above from other sources:

| Command | From | Writes |
|---|---|---|
| `python -m feeding_engine.import_transcripts <dataset>/sources/recordings/transcripts.jsonl` | the delivered dataset's team recordings: a JSON-lines file with id, source file, speaker and the Hindi / Hinglish / English lines of each clip | one audio + one transcript per row, under the record id |
| `python -m feeding_engine.import_stitched <stitched build>` | the stitched clips with their chunk lists, as `../indic_dataset_stitching/build.py` writes them (folder or zip) | one audio + one transcript per clip, with SEGMENTS |
| `python -m feeding_engine.import_batches <folders or zips>` | recording batches (one script file with many scripts + a `recording/` folder) | one audio + one transcript per script |

## 3. Step by step, for one clip

The example is `hp-3027`, a 53.5 s phone recording.

### Step 1: Preprocess (`preprocessor/`)

**Audio** (`audio.prepare`)

| In | Out |
|---|---|
| `<data>/audio/hp-3027.mp4` (AAC, 48 kHz, stereo) | `<out>/audio/hp-3027.wav` (16-bit, 24 kHz, mono) |
| | 16 kHz float samples for the aligners (memory only) |
| | duration rounded down to whole ms: `53.546` |

1. Decode with ffmpeg.
2. Average the channels.
3. Resample with soxr (VHQ).
4. Scale down if the peak is above full scale.
5. Write under a temporary name, then rename.

**Text** (`transcript.read_transcript` → `transcript.hindi_sentences`)

| In | Out |
|---|---|
| `ट्रैकिंग नंबर ZW, 4281, 18308 है …` | `ट्रैकिंग नंबर ज़ेड डब्ल्यू, फ़ोर टू एट वन, वन एट थ्री ज़ीरो एट है …।` |

- Each figure run is spelled out (`numbers.spell_out`). Digits use English names unless step 2 decides otherwise.
- Text is normalised to NFC, invisible characters are removed, and a danda is added if the sentence has no final
  punctuation.
- The sentences are split into words with the one tokeniser used everywhere (`text.tokenize`).

### Step 2: Align (`wordalignment/`)

**2a. Posteriors** (`WordAligner.posteriors`). Each model turns the 16 kHz audio into a matrix of frame
log-probabilities, 20 ms per frame:

| Model | File | Alphabet | How it runs |
|---|---|---|---|
| MMS | `mms.py` | 27 Latin letters | the whole clip at once |
| Hindi wav2vec2 | `hindi_wav2vec2.py` | Devanagari characters | 20 s windows, 15 s hop |

**2b. Digit reading** (`digit_reading.choose_readings`). For every figure run, both spoken forms are aligned on
the Hindi model's posteriors. Hindi digit names are used only if they score at least 0.05 higher. In `hp-3027` the
first two numbers stay English (scores 0.85 vs 0.09); the phone number `623, 646, 6991` switches to Hindi
(0.08 vs 0.95).

**2c. Viterbi alignment** (`ctc.align_words`). Each model aligns the final word list to its own posteriors:

- MMS aligns the uroman-romanised words: `ज़ेड` → `zedd`.
- The Hindi model aligns the Devanagari characters, with `|` between words.

Each produces one `WordSpan(start, end, score)` per word.

**2d. Fusion** (`fusion.fuse`). Two span lists become one time per word:

1. The clip's median offset between the models is removed.
2. **Agree within 80 ms:** keep the earlier start and the later end.
3. **Disagree:** keep the MMS span and flag the word `disagree`. Exception: for a run of disagreeing words in a
   row, when MMS's spans hold at least 40 points more silent frames than the Hindi model's (silence judged
   against the clip's own loudness), the run takes the Hindi model's spans (`second_aligner_chosen`). A whole run
   switches, so a stretched MMS word cannot overlap Hindi words beside it.
4. **Placed by one model only:** use it and flag `single_aligner`.
5. **Placed by neither:** interpolate and flag `interpolated`.
6. Force the times to be ordered, non-overlapping, at least 1 ms each, inside the clip, in whole ms.
7. **Calibrate the edges:** every word end moves 30 ms later and every start 10 ms earlier, into free time only
   (the gap after a word goes to its end first, the rest to the next start; touching words stay touching; nothing
   crosses the clip's edges or makes a word longer than 2 s). CTC aligners place ends early and starts a little
   late. `long_word` is decided before this step. `--pad-end` / `--pad-start` change it, 0 turns it off.

**Result:** an `Alignment` holding the times and flags per word, both models' spans, what the transcript checker
heard (`asr_text`, see below), the MMS greedy transcript (`asr_roman`) and the fusion statistics.

### Step 3: Generate (`generator/`)

**Record** (`record.build_record`, `record.sentences_with_times`):

- `hi_start` / `hi_end` of each sentence are its first word's start and last word's end.
- `en_text` is the ENGLISH line.
- `source` is `{corpus, source_file, start: 0, end: duration, synthetic: false}`, or the list of pieces for a
  stitched clip.

**Transcript check** (`wordalignment/indic_conformer.py`, `qa.transcript_flag`). The pipeline asks whether each
transcript matches what was said:

1. The checker ASR, AI4Bharat IndicConformer, listens to the clip. It was trained on short utterances and cannot
   read 34–59 s in one go, so the clip is cut into pieces of at most 15 s, each cut at the quietest 100 ms near
   the limit, and the pieces' text is joined. The clip itself is never cut.
2. The joined text is compared with the transcript, character by character after folding spelling variants.
3. Below 0.90 similarity the clip is held back as `asr_mismatch`. If the ASR heard almost nothing (`asr_failed`),
   the transcript was not checked at all, so it is held back too.

`--asr-check hindi_w2v2` switches to the older checker, the Hindi aligner's own greedy output, with its threshold
of 0.85. `--min-asr-similarity` sets another threshold; the stitched clips of the delivered dataset were decided
at 0.80.

**QA** (`qa.clip_features`, `qa.clip_flags`). These flags tell a person what to check:

| Flag | Raised when | Keeps the record out? |
|---|---|---|
| `asr_mismatch` | the checker's similarity to the transcript is below the threshold | yes |
| `asr_failed` | the checker produced under 3 characters per second, so the transcript is unchecked | yes |
| `speech_none`, `speech_unintelligible` | the transcript marks the clip as having no transcribable speech | yes |
| `unexpected_speech` | the checker hears clear speech in a clip marked `speech: none` | yes |
| `missing_translation` | the transcript has no ENGLISH section (only with `--english skip`) | yes |
| `translation_issues` | a machine translation failed a check: digits, numbers, lakh / crore, English, length | yes |
| `translation_unclear` | the translator marked a sentence as a best guess (imported translations) | no (listed in review.csv) |
| `unaligned_words` | a word neither model could place | yes |
| `over_60s` | clip longer than 60 s | yes |
| `word_too_long` | a word interval over 2 s: usually the aligner stretched a word across a pause, so that boundary is off; sometimes a long word said slowly | no (listen to the word) |
| `aligner_disagreement`, `low_score_words`, `long_word` | per-word problems, listed in `word_flags` | no |
| `hindi_digit_reading` | a number was read with Hindi digit names | no (listen once) |
| `digit_count_mismatch` | the digits in the Hindi and Hinglish lines differ | no |
| `clipping`, `long_edge_silence`, `late_first_word` | audio problems | no |

**Review list** (`generator/review.py`). For each clip, the places a person should listen to, with times: every
spoken number (with any ID-code letters), and every place where the checker heard something other than the
transcript (`heard_differently`, `not_heard`, `extra`). Spelling-only differences are left out. All of it goes
into `review.csv`.

**Validation** (`validate.validate_record`) checks every dataset rule:

- WAV format, duration and the 60 s cap;
- all source fields present;
- word times ordered and inside the clip;
- sentence punctuation, no digits or Latin letters, `en_text` present;
- `hi_words` equal to the words of the `hi_text`s.

A record with any problem is held back.

**Writing** (`writers.RunOutputs`, `textgrid.write_textgrid`). Each clip's lines are appended and flushed as soon
as it finishes, and the files are sorted by id at the end.

## 4. Output

```
<out>/
  manifest.jsonl        the dataset: one record per kept clip
  excluded.jsonl        {"record", "qa"} for each held-back clip, with the reasons
  qa.jsonl              QA for every clip
  review.csv            one row per place to listen: clip, status, start, end, kind, transcript, heard
  run_stats.json        settings, counts, hours, flag totals, models, library versions
  audio/<id>.wav        mono 16-bit 24 kHz
  textgrids/<id>.TextGrid   tiers: words, sentences, and each aligner's own spans (open in Praat)
```

A manifest record (`hi_words` shortened):

```json
{"id": "hp-3027", "audio": "audio/hp-3027.wav", "duration": 53.546, "speaker_id": "spk-017",
 "source": {"corpus": "team recordings (scripted read speech by consenting speakers)",
            "source_file": "audio/hp-3027.mp4", "start": 0.0, "end": 53.546, "synthetic": false},
 "sentences": [{"hi_text": "जी नमस्ते, मैं दीपिका शिंदे बोल रही हूँ अशोक विहार से, लिफ़ाफ़ा अठारह फ़रवरी को भेजा था।",
                "hi_start": 0.78, "hi_end": 7.66,
                "en_text": "Hello, this is Deepika Shinde from Ashok Vihar; I sent the envelope on the eighteenth of February."}],
 "hi_words": [{"w": "जी", "start": 0.78, "end": 0.92}, {"w": "नमस्ते", "start": 0.96, "end": 1.38}],
 "translation_method": "human: reference translation written with the script"}
```

The fields of `qa.jsonl` you will use most:

| Field | What it holds |
|---|---|
| `flags`, `excluded_for` | what to check and why the clip was held back |
| `word_flags` | `[{i, w, flags}]` for each flagged word |
| `transcript_check` | `hindi_sim` (the checker's similarity), `asr_model`, `min_hindi_sim` (the threshold used), `chars_per_s`, … |
| `asr_text` | what the checker heard; compare it with the transcript |
| `review` | the clip's `review.csv` rows |
| `figure_readings` | the English/Hindi scores and the choice for each number |
| `aligners` | both models' raw spans and scores per word |
| `audio` | peak, loudness, edge silence, clipping, gain applied |

## 5. Reviewing a run

1. **`review.csv`.** Open it in a spreadsheet and work clip by clip. `held_back` rows say why a clip is out of the
   dataset. For every other row, play the clip from `start` to `end`: `number` rows are every number the speaker
   read, the rest are places where the checker heard something else. If the transcript is wrong, fix the Hindi
   line in `<data>/transcript/<id>.txt` **and the ENGLISH line to match**, then rerun with `--reuse-audio`. The
   ASR makes mistakes too, so change the transcript only when you hear the difference.
2. **Flagged words.** For clips with `word_flags`, open `textgrids/<id>.TextGrid` with the WAV in Praat and check
   the listed words' times.

## 6. Code map

```
main.py                    full run: import (optional) -> English (given / auto / skip) -> preprocess -> align -> generate -> validate
feeding_engine/            stage 0 and the driver
  english.py               the English before alignment: check it is given, or complete it (archive, then model)
  ingest.py                pairs <data>/audio/<id>.* with <data>/transcript/<id>.txt
  engine.py                one clip through every stage; the run loop; `python -m feeding_engine`
  import_transcripts.py    a transcripts.jsonl and the recordings it names (the dataset's sources/recordings)
                           -> <data>/audio + <data>/transcript, each clip under its record id
  import_stitched.py       the stitched clips of ../indic_dataset_stitching -> <data>/audio + <data>/transcript
  import_batches.py        recording batches (folders or zips) -> <data>/audio + <data>/transcript
  prepare_text.py          punctuates and translates Hindi-only transcripts in place
  attach_english.py        puts English written after a run into its finished records, without aligning again
  use_archived_english.py  switches the transcripts to any translation kept in the archive, no model
  reflag.py                decides asr_mismatch / asr_failed again with another threshold, from the stored similarities
  refuse.py                fuses a finished run's word times again from its stored aligner spans
preprocessor/              stage 1
  audio.py                 any recording -> mono 16-bit 24 kHz WAV, 16 kHz copy in memory
  transcript.py            reads and writes transcript files; Hindi lines -> hi_text sentences
  numbers.py               figures and ID codes -> spoken Devanagari words
  text.py                  normalising, tokenising, similarity (one tokeniser for everything)
  punctuation.py           Cadence marks -> sentences; no word ever changes
  translation.py           digit-string protection and the checks on a translation; IndicTrans2 per sentence
  sarvam_translate.py      Sarvam-Translate, a whole clip per prompt with numbered lines; failing lines retried
  model_input.py           what the translator is given: letter codes as capitals, digit strings and amounts as figures
wordalignment/             stage 2
  aligner.py               WordAligner: both models -> fused word times + the checker's transcript
  mms.py, hindi_wav2vec2.py    the two CTC models
  indic_conformer.py       the transcript checker's ASR, read in pieces of at most 15 s cut at pauses
  ctc.py                   Viterbi alignment on the 20 ms frame grid
  fusion.py                two span lists -> one ordered time per word
  digit_reading.py         English or Hindi digit names, decided from the audio
generator/                 stage 3
  record.py                the manifest record
  qa.py                    flags, including the clip-level transcript check
  review.py                review.csv items: spoken numbers and where the checker heard something else
  validate.py              every dataset rule; `python -m generator.validate`
  textgrid.py              Praat TextGrids
  writers.py               manifest / excluded / qa / review.csv / run_stats files
  export.py                an upload folder: manifest.jsonl + its WAVs only; hours by the rules
```
