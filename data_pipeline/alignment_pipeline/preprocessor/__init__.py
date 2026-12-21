# Stage 1: turn raw inputs into what the aligners need.
#
# - audio.py       any recording -> mono 16-bit 24 kHz WAV (+ a 16 kHz copy in memory)
# - transcript.py  data/transcript/<id>.txt -> Transcript (Hindi / Hinglish / English lines)
# - numbers.py     figures and ID codes ("ZW, 4281") -> spoken Devanagari words
# - text.py        normalisation, tokenisation and similarity shared by every stage
