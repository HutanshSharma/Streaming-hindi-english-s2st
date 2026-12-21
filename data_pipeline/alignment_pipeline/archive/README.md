# Archived text of the stitched clips

The pipeline rebuilds the records of the stitched IndicVoices/HiACC clips from the source audio and these two
files, without running the punctuation or translation models again.

| File | What it holds |
|---|---|
| `transcripts_100h.zip` | `transcript/<id>.txt` for all 18,519 stitched clips: the header, the HINDI sentences (the corpus's words, punctuated by Cadence), the ENGLISH (Sarvam-Translate; IndicTrans2 for lines it left in another script) and the SEGMENTS. The English is the machine translation as the pipeline wrote it, before the manual audit (`../../audit`) |
| `translation_archive.jsonl.gz` | the 24,893 machine translations the pipeline's translators wrote for these clips (Sarvam-Translate, and IndicTrans2 for the fallback lines), with the raw model output and the issues each check found |

The rebuild, which `../../rebuild.py` runs as its `align-indic` stage:

```bash
python -m feeding_engine.import_stitched <stitched build> --data <data>      # the audio, and each clip's chunk list
python -m zipfile -e archive/transcripts_100h.zip <data>                      # the archived transcripts
python main.py --data <data> --out <out> --english given --min-asr-similarity 0.80
```

`import_stitched` keeps a transcript that is already there with the same words, so the two first steps work in
either order. `../HOW_TO_RUN.md`, recipe B, has the checks that were made on this route.

`translation_archive.jsonl.gz` is not needed for that. Unpacked as `<data>/translation_archive.jsonl`, it lets
`--english auto` take the English of any transcript whose Hindi lines it holds, without a model.
