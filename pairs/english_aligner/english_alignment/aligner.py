"""EnglishWordAligner: both aligners and the transcript check, one call per clip, one fused result.

    aligner = EnglishWordAligner("cuda")
    result = aligner.align(wave_16k, words, duration)

The same steps as the Part A Hindi aligner (data_pipeline/alignment_pipeline/wordalignment/aligner.py): posteriors from
two CTC models, Viterbi alignment of the word list on each, fusion (english_alignment/fusion.py), the dataset
rules. Changed: English models (english_alignment/models.py), no digit reading (the English has no digits), the
transcript check uses the English model's own greedy output, and there is no edge calibration.
"""
import difflib
from dataclasses import dataclass

from english_alignment.fusion import SWITCH_MARGIN, fuse, silent_frames
from english_alignment.models import EnglishWav2Vec2Aligner, MMSAligner, letters


@dataclass
class Alignment:
    words: list
    times: list            # [(start, end)] per word, fused and rule-checked, seconds in the clip
    word_flags: list       # [[flag, ...]] per word
    stats: dict            # fusion statistics
    spans: dict            # {model name: [WordSpan or None per word]}
    asr_text: str          # what the English model heard (greedy), lower case
    asr_similarity: float  # 0..1, its letters against the target text's letters
    duration: float


def similarity(heard, words):
    """Character similarity of two texts after keeping only letters, apostrophes and single spaces."""
    a = " ".join(filter(None, (letters(w) for w in heard.split())))
    b = " ".join(filter(None, (letters(w) for w in words)))
    return round(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), 4) if a or b else 1.0


class EnglishWordAligner:
    def __init__(self, device="cuda", tolerance=0.08, min_word_s=0.02, switch_margin=SWITCH_MARGIN):
        self.mms = MMSAligner(device)                    # primary: trained for alignment
        self.english = EnglishWav2Vec2Aligner(device)    # second opinion on every word, and the transcript check
        self.tolerance, self.min_word_s, self.switch_margin = tolerance, min_word_s, switch_margin
        self.device = self.mms.device

    @property
    def sources(self):
        return {self.mms.name: self.mms.source, self.english.name: self.english.source}

    def align(self, wave_16k, words, duration=None):
        """duration: the clip length the times must fit in (default: the 16 kHz audio's length). The runner
        passes the 24 kHz file's duration, rounded down to whole ms."""
        mms_lp, en_lp = self.mms.emission(wave_16k), self.english.emission(wave_16k)
        mms_spans = self.mms.align(wave_16k, words, mms_lp)
        en_spans = self.english.align(wave_16k, words, en_lp)
        duration = duration if duration is not None else len(wave_16k) / self.mms.sample_rate
        times, flags, stats = fuse(mms_spans, en_spans, duration, self.tolerance, self.min_word_s,
                                   silent=silent_frames(wave_16k, self.mms.sample_rate),
                                   switch_margin=self.switch_margin)
        heard = self.english.greedy_text(en_lp)
        return Alignment(words=list(words), times=times, word_flags=flags, stats=stats,
                         spans={self.mms.name: mms_spans, self.english.name: en_spans},
                         asr_text=heard, asr_similarity=similarity(heard, words), duration=duration)
