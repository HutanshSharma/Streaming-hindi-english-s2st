# Stage 6: the final English review

> **Public copy:** `corrections.jsonl` is not included. See [NOT_INCLUDED.md](../../NOT_INCLUDED.md).

The mid-term review of the dataset found that a number of translations altered the meaning of the Hindi. After
it, the English of the whole dataset was read again against the Hindi transcripts and corrected. This folder
holds the result of that review and the script that applies it, so the review is a step that can be run again
and not a hand-edited manifest.

Only the English changes. The Hindi transcripts, the word times, the sentence times, the ids, the speakers, the
sources and the audio are the same as at the mid-term, so the alignment did not have to be run again.

## What was done

| Records | What was done | `kind` |
|---|---|---|
| 15,607 stitched IndicVoices/HiACC clips whose English was machine translation, not reviewed at the mid-term | The earlier machine English was read manually against the Hindi transcript. Where a translation was wrong, the line was translated again with the help of Claude Sonnet 4.5, with the whole clip as context and one English line per Hindi sentence | `retranslated` |
| 1,173 stitched clips whose English the team had already corrected by hand in the audit (stage 4), and 1,122 team recordings | The English was read manually against the Hindi transcript, and the lines with errors were corrected | `corrected` |
| 2,014 records (538 audited stitched clips, 1,476 team recordings) | read in the same way; no line needed a change | not in the file |

Claude Sonnet 4.5 is a closed model used through its API. It is declared here and in the records'
`translation_method`, as the problem statement asks for closed or paid APIs used to build data (§10.2). It was
used only on the 15,607 records of the first row.

The English follows these rules:

- one English line for each Hindi sentence, carrying exactly that sentence's content: nothing added, nothing
  dropped, nothing moved between lines;
- plain spoken English; fillers, stutters and abandoned false starts are left out;
- a self-correction is kept as spoken ("fifty thousand, sorry, sixty thousand"), and a sentence the speaker cut
  off ends with "...";
- numbers in words, with the speaker's grouping; lakh and crore are kept;
- every name the speaker says is in the English; codes spelled letter by letter are written as capital letters;
- every negation and every question of the Hindi is in the English.

**Manual work can contain human error.** A person can misjudge a translation, and such an error stays in the
dataset until someone finds it.

## Files

| File | What it is |
|---|---|
| `corrections.jsonl` | the records the review touched, one row each: 17,902 rows |
| `apply_final_english.py` | applies them to the merged manifest of stage 5; standard library only |

A row of `corrections.jsonl`:

```
{"record": "rec-000001", "kind": "retranslated", "en_text": {"0": "...", "2": "..."}}
```

- `record`: the record id of the delivered dataset. Stage 5 gives the records these ids, which is why this stage
  runs after it;
- `kind`: `retranslated` or `corrected`, as in the table above;
- `en_text`: the new English of the sentences that changed, by their position in the record's `sentences`,
  counted from 0. A sentence that is not listed keeps its English.

## What apply_final_english.py does

1. **English.** For every row it replaces `en_text` of the listed sentences.
2. **`translation_method`.** A `retranslated` record gets the wording "earlier machine English read manually
   against the Hindi transcript; where a translation was wrong, the line was translated again with the help of
   Claude Sonnet 4.5, whole clip as context, one English line per Hindi sentence". A `corrected` record keeps the
   method it has and gets "; English then read manually against the Hindi transcript, and lines with errors
   corrected" added at its end.
3. **Checks.** The run stops, and writes nothing, if a row names a record or a sentence the manifest does not
   have, or if a new English line is empty or contains Devanagari.

Records without a row are written byte for byte. Next to the kept copy of its input it writes `changes.csv`,
with the old and the new English of every changed sentence. A second run on its own output changes nothing.

## What the review changed

| | Records | Sentences changed |
|---|---|---|
| `retranslated`: IndicVoices clips | 15,496 | 42,170 |
| `retranslated`: HiACC clips | 111 | 201 |
| `corrected`: IndicVoices clips | 1,087 | 2,335 |
| `corrected`: HiACC clips | 86 | 109 |
| `corrected`: team recordings | 1,122 | 2,103 |
| **total** | **17,902** | **46,918** of the dataset's 71,747 |

In 622 of the `retranslated` records no line changed; they carry the new `translation_method` all the same,
because their English went through the same review. So 17,280 records have at least one changed sentence.

The English from before this review is kept in three places:

- the manifest stage 5 writes, which `../rebuild.py` keeps as `<work>/final_english/manifest_before.jsonl`. It is
  the manifest of the mid-term dataset;
- `sources/recordings/transcripts.jsonl` in the dataset, whose `en` lines are the team recordings' English as it
  was before this review. It is an input of the pipeline (stage 3) and was left as it is;
- the earlier archives of the machine English (`../alignment_pipeline/archive/`) and of the audit (`../audit/`).

## Run

```bash
python apply_final_english.py --manifest <work>/merged/manifest.jsonl --corrections corrections.jsonl --out <work>/merged/manifest.jsonl --keep-before <work>/final_english/manifest_before.jsonl
```

`../rebuild.py` runs this command in its `assemble` stage, after the folders are split and before the
organisers' validator. At the end it prints its counts, which on the manifest of stage 5 are the ones in the
table above. Run after stage 5, it reproduces the delivered `manifest.jsonl` byte for byte.

| Argument | Meaning |
|---|---|
| `--manifest <file>` | the merged manifest of stage 5 |
| `--corrections <file>` | `corrections.jsonl` |
| `--out <file>` | the final manifest. It may be the same file as `--manifest` |
| `--keep-before <file>` | where to keep the manifest as it was before this stage |
| `--changes <file>` | the change log. Default: `changes.csv` next to `--keep-before`, or next to `--out` |
| `--retranslated-wording`, `--corrected-wording` | the two `translation_method` wordings, with the texts above as defaults |
