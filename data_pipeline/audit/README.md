# Stage 4: the manual translation audit

After the alignment pipeline (stage 3) had written the manifest of the IndicVoices and HiACC clips, the team read
the machine-translated English against the Hindi, sentence by sentence, and wrote down a decision for every
sentence it reviewed. `apply_audit.py` applies those decisions to the pipeline's manifest, so the audit is a step
that can be run again and not a hand-edited file.

The problem statement permits both kinds of correction (§3, Part A): the way of translating is left to the team
("How you translate is up to you"), and for the Hindi transcript "manual correction is allowed", which here means
punctuation only.

The team recordings are not part of the audit: their English is the recording script's reference translation,
corrected by hand together with the Hindi (`sources/recordings/transcripts.jsonl` in the dataset), not a machine
translation.

## Files

| File | What it is |
|---|---|
| `decisions.json` | the 2,203 reviewed sentences, one entry each |
| `apply_audit.py` | applies them to the pipeline's manifest; standard library only |

The fields of an entry in `decisions.json`:

- `dataset`: always `indic_and_hiacc`;
- `record`: the clip id from the stitching stage, for example `domain-3f5c22304368`. A record carries this id
  until stage 5 gives it its `rec-` number, which is why the audit runs before the merge;
- `sentence`: the position of the sentence in the record's `sentences`, counted from 0;
- `decision`: `edit` or `no_change`;
- `en_text_new`: the corrected English, or empty;
- `hi_text_new`: the Hindi sentence with corrected punctuation, or empty.

## What apply_audit.py does

1. **Encoding repairs**, on every record and without a decision: a vowel sign typed in two parts (ा + े for ो),
   a nukta typed after the vowel sign, and a sign typed twice are fixed in `hi_text` and `hi_words` together. The
   word stays the same word; only its characters change.
2. **The reviewed decisions.** `en_text` is replaced by `en_text_new`. `hi_text` is replaced by `hi_text_new`
   only when its words are exactly the old ones, so only punctuation can differ; an edit that changes a Hindi
   word is refused and reported, and so is an English correction that contains another script.
3. **A check after every record:** `hi_words` must still be exactly the words of `hi_text`, or the run stops.

Records without a change are written byte for byte. Next to `--out` it writes `changes.csv` (every change, with
the old and the new text) and `review_log.csv` (every reviewed sentence and what was done with it, including
"checked, no change needed"). In `changes.csv` the `reason` column is filled only for the encoding repairs; in
`review_log.csv` it is empty.

## What the audit changed

| | |
|---|---|
| sentences reviewed | 2,203 of the manifest's 52,248, which is 4.2 % (1,926 from IndicVoices clips, 277 from HiACC clips), in 1,941 records |
| sentences changed by the review | 1,996; 132 of them in both the English and the Hindi punctuation |
| English corrected | 1,939 sentences, in 1,711 records |
| Hindi punctuation corrected | 189 sentences |
| reviewed and left as they were | 207 sentences |
| Hindi edits refused | 1: it changed a word. The English correction of the same sentence was applied |
| encoding repairs | 244 sentences |
| records with a Hindi punctuation or encoding change | 404 |
| records changed in all | 1,963 of 17,318 |

No word was added, removed or replaced, and no time, id, speaker, source or audio field changed, so the word
alignment did not have to be run again.

Typical corrections of the English: a wrong meaning, a part of the sentence left out, a question turned into a
statement, a negation lost or added, a number or the letters of an ID rendered wrongly, a speaker's
self-correction dropped, and words the translator had added (a gloss in brackets, an expanded acronym, an ending
for a sentence the speaker had cut off).

The English from before the audit is kept in two places: the transcripts the pipeline was fed
(`../alignment_pipeline/archive/transcripts_100h.zip`) and the pipeline's manifest as it was written
(`../build_dataset/archive/indic_pipeline_output.jsonl`).

In the delivered manifest, the 1,711 records with an English correction end their `translation_method` with
"reviewed and corrected manually" instead of "not reviewed". That is done in stage 5 by
`../build_dataset/stamp_translation_method.py`, which reads the same `decisions.json`. Records whose only change
was Hindi punctuation or encoding keep "not reviewed", because their translation was not touched.

That is the manifest as stage 5 writes it, which was the mid-term dataset. After the mid-term the English of the
whole dataset was read again (stage 6, `../final_english`); the `translation_method` of the delivered manifest
is the one that stage writes.

## Run

```bash
python apply_audit.py --manifest ../build_dataset/archive/indic_pipeline_output.jsonl --decisions decisions.json \
    --dataset indic_and_hiacc --out <work>/audit/manifest_indic.jsonl
```

`--manifest` is stage 3's manifest for the stitched clips: the archived one, as above, or
`<work>/pipe/out_indic/manifest.jsonl` after a run of the pipeline. `../rebuild.py` runs this command as the
first step of its `assemble` stage. At the end it prints its counts, which on the archived manifest are the ones
in the table above.
