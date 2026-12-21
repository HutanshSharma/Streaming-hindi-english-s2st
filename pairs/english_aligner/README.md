# English word aligner

When is each English word spoken in a Bulbul clip? This folder gives every word of every clip a start and an
end time. `pairs/build_pairs.py` then adds each clip's offset on the Hindi timeline, and the fine-tuner uses the
times to place the text tokens under the audio.

| File | What it is |
|---|---|
| `align_english.py` | runs the aligner over a list of clips, one output line per clip |
| `english_alignment/` | the aligner itself: `aligner.py`, `models.py`, `ctc.py`, `fusion.py` |
| `requirements_aligner.txt` | the versions it ran with (torch 2.12.1, torchaudio 2.11.0, numpy 2.1.3; Python 3.11, Windows) |

## How to run

```
python align_english.py --pairs <bulbul folder>/pairs.jsonl --root <bulbul folder> --out <bulbul folder>/english_words.jsonl
```

`--pairs` is the clip list written by `pairs/bulbul/bulbul_tts.py`: one JSON line per clip with `record_id`,
`sentence`, `target_text` and `audio` (path relative to `--root`). Each clip gives one output line:

```json
{"record_id": "rec-000001", "sentence": 0, "audio": "audio/000/rec-000001_s00_en.wav", "duration": 3.421,
 "words": [{"word": "Impress", "start": 0.06, "end": 0.48}],
 "flags": {"3": ["disagree"]}, "asr_text": "...", "asr_similarity": 0.97, "stats": {}}
```

`words` are the target text split on spaces, in order, so they are exactly the words the model is trained on.
Times are seconds from the start of the clip, in whole milliseconds, ordered, non-overlapping, at least 1 ms
each and inside the clip. Running it again resumes: clips already in `--out` are skipped. Both models download
through torchaudio on first use; no token is needed.

## How it works

The same steps as the Part A Hindi aligner (`data_pipeline/alignment_pipeline/wordalignment/`), with English
models:

1. The 24 kHz clip is resampled to 16 kHz.
2. Two CTC models each place every word by forced alignment (Viterbi, 20 ms frames):
   - `torchaudio.pipelines.MMS_FA`, the primary aligner (CC BY-NC 4.0);
   - `torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H`, the second opinion: wav2vec 2.0 Large, pre-trained on
     Libri-Light and fine-tuned on 960 h of LibriSpeech (MIT).

   Words go in as plain English letters and apostrophes.
3. `fusion.py` joins the two results:
   - the clip's median offset between the two models is removed first;
   - where the models agree within 80 ms, the word takes the earlier start and the later end;
   - where they disagree, the primary's time is kept and the word is flagged `disagree`;
   - exception: for a run of disagreeing words in which the primary's spans hold at least 0.4 more silent
     frames (as a share) than the second model's, the run takes the second model's times;
   - a word placed by one model only takes that model's time; a word placed by neither shares the gap between
     its neighbours; both are flagged.
4. Transcript check: the second model's own greedy transcript is compared with the target text
   (`asr_similarity`, 0 to 1). Below 0.85 the clip is flagged for a listen; it is not dropped.

Differences from the Part A aligner: English models, no romanisation, no digit reading, and no edge calibration
(Part A widened ends by 30 ms and starts by 10 ms; here the times are the aligners' own).

## The run behind the submitted model

All 71,747 clips were aligned, with no violation of the rules on the times. On a 240-clip test the two models
differed by a median of 14 ms on starts and 20 ms on ends, and 1.6 % of the words were flagged `disagree`. Speed:
7.6 clips per second on a laptop GPU with 8 GB.

Two files in `pair_manifests/inputs/` hold the result:

- `english_words.jsonl.gz` is this script's output, as written, for the first take of all 71,747 clips. Its
  transcript check put 5,075 clips below 0.85.
- `english_alignment.jsonl.gz` is what the pair builder reads: each clip's row of the clip list with the take
  that was used, its words and times, the per-word flags (named `word_flags` there) and the similarity. For the
  71,673 clips whose first take was used, the words, flags and similarity are equal to those in
  `english_words.jsonl.gz`. The 74 clips that were synthesised again
  (`pairs/bulbul/README.md`) carry the alignment of their new take.

`pairs/check_alignment.py` checks `english_alignment.jsonl.gz` against the clip list; its report is
`training_logs/evidence/alignment_check.txt`.

`take_choice/` holds the step in between: which clips were synthesised again, the alignment of every new take,
the take each redone clip uses, and `join_takes.py`, which writes `english_alignment.jsonl.gz` from these files.
Run on the repository's files it rebuilds that file byte for byte, all 71,747 rows (`take_choice/README.md`).

