# Stage 2: when was each word spoken?
#
# - aligner.py        WordAligner: runs both models, aligns, fuses -> Alignment
# - mms.py            MMS forced-alignment model (romanised text)
# - hindi_wav2vec2.py Hindi wav2vec2 model (Devanagari text, also the ASR check)
# - ctc.py            the shared CTC Viterbi step and the 20 ms frame grid
# - fusion.py         two sets of word spans -> one ordered list of word times
# - digit_reading.py  English or Hindi digit names, decided from the audio
# - indic_conformer.py the transcript checker's ASR, read in pieces of at most 15 s
