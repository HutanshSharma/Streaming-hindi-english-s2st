# Stage 0 and the driver: find the inputs, feed every clip through the pipeline.
#
# - ingest.py             pair data/audio/<id>.* with data/transcript/<id>.txt
# - engine.py             run one clip through preprocessor -> wordalignment -> generator
# - __main__.py           `python -m feeding_engine --data data --out out/parta`
# - import_batches.py     turn recording-batch folders or zips into data/audio + data/transcript
# - import_stitched.py    turn the stitched clips of ../indic_dataset_stitching into data/audio + data/transcript
# - import_transcripts.py turn a transcripts.jsonl (the dataset's sources/recordings) into data/audio + data/transcript
# - prepare_text.py       punctuate and translate Hindi-only transcripts in place
# - attach_english.py, use_archived_english.py, reflag.py, refuse.py   post-run steps that need no model
