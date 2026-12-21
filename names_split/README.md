# names_split: names by kind on the test set

> **Public copy:** the volunteers' rows are removed from `name_labels.tsv`. `names_split.json` is unchanged and covers every clip. See [NOT_INCLUDED.md](../NOT_INCLUDED.md).

`eval/score.py` has one pooled kind for names: every capitalised word of a reference sentence that does
not start the sentence. For the report (section 5.3, Tables 5 and 6) these name words were sorted into
**persons, places, organisations, products and other names**. Whether a word is found is `score.py`'s
own result, so the five kinds add up to the pooled figure.

## Files

| File | What it is |
|---|---|
| `extract_names.py` | Lists every name word of the 415 test references as `score.py` counts it, with the run of capitalised words around it (its phrase) and whether each model's speech and text stream contain it. |
| `labels.py` | The kind of each of the 356 phrases, read in its sentence. Phrases not listed are persons. |
| `split_names.py` | Share found by kind for the base, supervised set A and the final model; 95 % range by resampling records, as in `score.py`. |
| `name_labels.tsv` | Output: every name word with its kind and result (speech and text, base and final). |
| `names_split.json` | Output: the figures of Tables 5 and 6. |

Judgement calls: housing societies, colonies, landmarks and temples are
places; schools, hospitals, shops, banks, parties and apps are organisations; phone, car and grocery
brands are products; a word that is part of an organisation's name (for example "Jammu" in "Jammu and
Kashmir Gramin Bank") takes the organisation's kind.

## Run

From the repository root, with the saved test runs (`base_test`, `full_sft_A_test`,
`grpo3_t05k25_test`, each with `outputs.jsonl` and `asr.jsonl`) and the manifest the model was trained on:

```
python names_split/extract_names.py --score eval/score.py --eval training_logs/eval --manifest <dataset>/manifest.jsonl
python names_split/split_names.py
```

`<dataset>` is the Part A dataset (private). Python 3.9+, standard library only. Run this way, the two scripts write `name_labels.tsv` and `names_split.json` byte for byte as they are here (`occurrences.jsonl` and `phrases.tsv`, the intermediate files, are not kept). Expected output (speech, % of name words found):

| Kind | n | Base | Supervised A | Final | Final, text stream |
|---|---|---|---|---|---|
| Persons | 324 | 77.78 | 88.58 | 84.26 | 92.59 |
| Places | 240 | 78.33 | 76.25 | 76.67 | 89.17 |
| Organisations | 271 | 58.30 | 71.22 | 66.42 | 85.24 |
| Products | 48 | 85.42 | 77.08 | 87.50 | 89.58 |
| Other | 13 | 84.62 | 84.62 | 84.62 | 92.31 |
| All names | 896 | 72.54 | 79.35 | 77.01 | 89.29 |

The "all names" row equals `score.py`'s pooled name score (Table 4 of the report and Appendix D);
`extract_names.py` checks that its name list is identical to `score.reference_names` for every sentence.
