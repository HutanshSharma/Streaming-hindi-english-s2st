"""When is each English word spoken in a Bulbul clip? The Part A Hindi word-alignment pipeline, for English.

- aligner.py  EnglishWordAligner: runs both models, aligns, fuses -> Alignment
- models.py   MMS (primary) and English wav2vec2 (second opinion and transcript check)
- ctc.py      the shared CTC Viterbi step and the 20 ms frame grid (unchanged from Part A)
- fusion.py   two sets of word spans -> one ordered list of word times (Part A's, without the edge calibration)

Run it with align_english.py in the project root.
"""
