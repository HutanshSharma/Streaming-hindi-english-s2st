# Training-pair manifests

> **Public copy:** only the build settings, checksums and a 25-row sample (`A/sample_25_rows.jsonl`) are here. See [NOT_INCLUDED.md](../NOT_INCLUDED.md).

Every file here is gzip-compressed JSON lines (`gunzip -k <file>` or Python's `gzip.open`).
`sha256_uncompressed.txt` gives the SHA-256 of each file after unpacking.

| File | Rows | What a row is |
|---|---|---|
| `A/pairs_manifest.jsonl.gz` | 18,973 | one training pair of pair set A, the set the submitted model was trained on |
| `B/`, `D/` | 18,973 each | the same records with the English placed earlier (B) or later (D); B was trained in full for comparison, D in a 500-step trial |
| `A_val/`, `B_val/`, `D_val/` | 438 each | the validation records, built with the same settings; used for the dev loss and quick scores during training, never trained on |
| `<set>/build_info.json` | | the placement settings and the timing statistics of the set. No record was skipped in any set |
| `token_grids/A/train.jsonl.gz`, `dev.jsonl.gz` | 18,973 / 438 | the manifest the fine-tuner read for pair set A. Its SHA-256 is the `pairs_manifest_sha256` in `../training_logs/runs/full_sft_A/run.json` |
| `token_grids/B/` | | the same for pair set B (`runs/full_sft_B`) |
| `inputs/bulbul_clips.jsonl.gz` | 71,747 | one Bulbul clip: record id, sentence, target text, Bulbul settings, API request id, time, SHA-256 of the audio |
| `inputs/english_alignment.jsonl.gz` | 71,747 | the word times of one Bulbul clip, before placement: the clip's row of the clip list, the take that was used (`take`), its words with their times, the per-word flags and the similarity of the transcript check |
| `inputs/english_words.jsonl.gz` | 71,747 | the aligner's own output (`pairs/english_aligner/align_english.py`) for the first take of every clip: word times, flags, what the second model heard (`asr_text`), the similarity and the fusion statistics. For the 71,673 clips whose first take was used, the words, flags and similarity are equal to those in `english_alignment.jsonl.gz`; the 74 clips that were synthesised again carry the alignment of their new take there |

A row of `pairs_manifest.jsonl`:

- `record_id`: the Part A record id; `hi_audio`: its audio in the dataset;
- `bulbul`: the Bulbul settings of the English speech (`bulbul:v3`, `shubh`, `en-IN`, 24000 Hz, pace 1.0,
  temperature 0.6);
- `sentences`: for every sentence the `target_text` that was synthesised (the dataset's `en_text`), the Bulbul
  clip and its SHA-256, the Hindi sentence's times, where the English was placed (`en_start`, `en_end`), the
  delay drawn (`delta`), the silences inserted (`pauses`) and every word with its start and end on the shared
  timeline;
- `en_track`, `en_duration`, `en_speech_end`: the English track built for the record.

`../TRAINING.md`, section 3, describes how the pairs were built, and `../finetuner_initial/README.md` how a pair
becomes the token grid the model trains on.
