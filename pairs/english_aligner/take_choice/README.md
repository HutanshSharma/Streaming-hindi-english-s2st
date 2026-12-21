# Take choice and join: from the aligner's output to `english_alignment.jsonl.gz`

> **Public copy:** only the two scripts are included, not the data files. See [NOT_INCLUDED.md](../../../NOT_INCLUDED.md).

`align_english.py` aligns the first take of every Bulbul clip (`pair_manifests/inputs/english_words.jsonl.gz`).
The pair builder reads `pair_manifests/inputs/english_alignment.jsonl.gz` instead: one row per clip with the take
that was used. This folder holds the step in between: which clips were synthesised again, which take each of
them uses, and the join.

| File | What it is |
|---|---|
| `choose_takes.py` | picks the clips to synthesise again, the clips for a second try, and the take each redone clip uses |
| `join_takes.py` | writes one row per clip with the chosen take's description and word times |
| `tts_resynth_candidates.csv` | the 76 badly spoken clips, and why |
| `changed_english/pairs.jsonl`, `english_words.jsonl` | the first redo: 76 new takes (text, settings, audio SHA-256, which original each replaces, why) and their alignment by `align_english.py` |
| `changed_english/take2_candidates.csv` | the 14 clips given a second redo, and why |
| `changed_english/take2/pairs.jsonl`, `english_words.jsonl` | the second redo: 14 new takes and their alignment |
| `changed_english/use.jsonl` | the take chosen for each of the 76 clips, with every take's score |

No audio is included (Bulbul output); every take's SHA-256 is in its `pairs.jsonl`.

## What was done

1. `align_english.py` on all 71,747 clips.
2. `choose_takes.py candidates`: 76 clips. "Extra speech": at least 6 words, and the recogniser heard over
   1.35 times the letters of the text, or the clip is over 1.8 times as long as its text needs (0.01 s +
   0.0516 s per character). "Heard very differently": at least 8 words and `asr_similarity` below 0.6.
3. `../../bulbul/resynth_tts.py` synthesised the 76 again with the same text and settings, and
   `align_english.py` aligned the new takes.
4. `choose_takes.py take2`: the 14 clips whose new take scored lower than the original, or where both scored
   below 0.6, were synthesised and aligned once more.
5. `choose_takes.py choose`: every take scores `asr_similarity - 0.3 x (length ratio above 1.4)`; the highest
   wins, and a redone take wins a tie. Result: 66 first redo, 8 second redo, 2 kept the original. The two
   winners still below 0.6 (rec-008177 sentence 2, rec-019259 sentence 6) were listened to
   and sound right; their low score is the recogniser's.
6. `join_takes.py`: the original take's row for every clip, except the 74 where `use.jsonl` names a redone take;
   those take their description and word times from that take, plus `replaces` (the original's SHA-256 and the
   reason). Rows are sorted by record and sentence.

## Checking it

From this folder, with the repository's files (`.gz` is read as it is):

```
python join_takes.py --pairs ../../../pair_manifests/inputs/bulbul_clips.jsonl.gz \
    --words ../../../pair_manifests/inputs/english_words.jsonl.gz --changed changed_english \
    --out joined_rebuilt.jsonl --check ../../../pair_manifests/inputs/english_alignment.jsonl.gz
```

It prints `71747 clips (71673 original take, 74 redone)` and `identical to ..., row for row`; the rebuilt file's
SHA-256 is the one listed for `inputs/english_alignment.jsonl` in `pair_manifests/sha256_uncompressed.txt`.
`--audio-root <folder>` also checks every chosen WAV against its SHA-256, when the Bulbul audio is at hand.

`choose_takes.py` reads the full run's folder (`--tts`) and a split file (`--split`, used only for the `part`
column of the candidate list), which are not in this repository; it writes its files in place, so run it on a
copy. Its outputs are the three choice files above.

Python 3.10 or later, standard library only.
