# WordAligner: both aligners and the transcript checker, one call per clip, one fused result.
#
#     aligner = WordAligner("cuda")
#     posteriors = aligner.posteriors(wave_16k)          # run each aligner once per clip
#     alignment = aligner.align(wave_16k, words, posteriors)
#
# checker picks the ASR whose text the transcript check compares with the transcript:
# "indic_conformer" (default, wordalignment/indic_conformer.py) or "hindi_w2v2" (the
# Hindi aligner's own greedy output, the older and weaker checker).
import statistics
from dataclasses import dataclass, replace

from wordalignment.fusion import PAD_END, PAD_START, SWITCH_MARGIN, fuse, silent_frames
from wordalignment.hindi_wav2vec2 import HindiWav2Vec2Aligner
from wordalignment.indic_conformer import IndicConformerASR
from wordalignment.mms import MMSAligner

CHECKERS = ("indic_conformer", "hindi_w2v2")


@dataclass
class Alignment:
    words: list
    times: list            # [(start, end)] per word, fused and rule-checked
    word_flags: list       # [[flag, ...]] per word
    stats: dict            # fusion statistics (disagreements, offsets, ...)
    spans: dict            # {model name: [WordSpan or None per word]}
    asr_text: str          # what the checker ASR heard (Devanagari); the transcript check compares it
    asr_model: str         # which ASR produced asr_text
    asr_roman: str         # MMS greedy transcript (romanised, no spaces)
    romanized: list        # uroman form of each word
    duration: float


class WordAligner:
    def __init__(self, device="cuda", tolerance=0.08, min_word_s=0.02, checker="indic_conformer", piece_s=15.0,
                 switch_margin=SWITCH_MARGIN, pad_start=PAD_START, pad_end=PAD_END):
        if checker not in CHECKERS:
            raise ValueError(f"checker must be one of {CHECKERS}, not {checker!r}")
        self.mms = MMSAligner(device)                # primary: trained for alignment
        self.hindi = HindiWav2Vec2Aligner(device)    # second opinion on every word
        self.checker = IndicConformerASR(device, piece_s) if checker == "indic_conformer" else None
        self.checker_name = checker
        self.tolerance, self.min_word_s, self.switch_margin = tolerance, min_word_s, switch_margin
        self.pad_start, self.pad_end = pad_start, pad_end
        self.device = self.mms.device

    @property
    def sources(self):
        models = {self.mms.name: self.mms.source, self.hindi.name: self.hindi.source}
        if self.checker:
            models[self.checker.name] = self.checker.source
        return models

    # Frame log-probabilities of both models; computed once and reused for every alignment of the clip.
    def posteriors(self, wave_16k):
        return {self.mms.name: self.mms.emission(wave_16k), self.hindi.name: self.hindi.emission(wave_16k)}

    # What the checker ASR hears in the whole clip (the transcript check compares it).
    def check_text(self, wave_16k, hindi_lp=None):
        if self.checker:
            return self.checker.transcribe(wave_16k)
        return self.hindi.greedy_text(hindi_lp if hindi_lp is not None else self.hindi.emission(wave_16k))

    # duration: length of the clip the times must fit in (default: the 16 kHz audio's length).
    # The pipeline passes the 24 kHz file's duration, rounded down to whole ms.
    # check=False skips the checker ASR (align_segments runs it once for the whole clip).
    def align(self, wave_16k, words, posteriors=None, duration=None, check=True):
        posteriors = posteriors or self.posteriors(wave_16k)
        mms_lp, hindi_lp = posteriors[self.mms.name], posteriors[self.hindi.name]
        mms_spans = self.mms.align(wave_16k, words, mms_lp)
        hindi_spans = self.hindi.align(wave_16k, words, hindi_lp)
        duration = duration if duration is not None else len(wave_16k) / self.mms.sample_rate
        times, flags, stats = fuse(mms_spans, hindi_spans, duration, self.tolerance, self.min_word_s,
                                   silent=silent_frames(wave_16k, self.mms.sample_rate), switch_margin=self.switch_margin,
                                   pad_start=self.pad_start, pad_end=self.pad_end)
        return Alignment(
            words=list(words), times=times, word_flags=flags, stats=stats,
            spans={self.mms.name: mms_spans, self.hindi.name: hindi_spans},
            asr_text=self.check_text(wave_16k, hindi_lp) if check else "",
            asr_model=self.checker_name, asr_roman=self.mms.greedy_text(mms_lp),
            romanized=[self.mms.romanize(w) for w in words], duration=duration,
        )

    # Align a clip stitched from several recordings, one piece at a time.
    #
    # segments: [{start, end, n_words}] in clip seconds, in order; their n_words add up to
    # len(words). Each piece is cut out and aligned on its own, so its words land inside
    # it: no word in a stitched pause, and no drift across a join. Times come back in clip
    # seconds. The checker hears the whole clip once.
    def align_segments(self, wave_16k, words, segments, duration):
        if sum(s["n_words"] for s in segments) != len(words):
            raise ValueError(f"segments hold {sum(s['n_words'] for s in segments)} words, the transcript {len(words)}")
        sr, first, parts = self.mms.sample_rate, 0, []
        for seg in segments:
            if seg["n_words"] == 0:
                continue
            a, b = int(round(seg["start"] * sr)), min(len(wave_16k), int(round(seg["end"] * sr)))
            seg_words = words[first:first + seg["n_words"]]
            first += seg["n_words"]
            piece = wave_16k[a:b]
            part = self.align(piece, seg_words, duration=min(seg["end"], duration) - seg["start"], check=False)
            parts.append((seg["start"], part))
        return _merge(parts, words, duration, self.check_text(wave_16k), self.checker_name)


def _shift(span, by):
    return None if span is None else replace(span, start=round(span.start + by, 3), end=round(span.end + by, 3))


# One Alignment for the whole clip from per-piece Alignments [(piece start, Alignment)].
def _merge(parts, words, duration, asr_text, asr_model):
    times, flags, spans = [], [], {}
    for offset, part in parts:
        times += [(round(s + offset, 3), round(e + offset, 3)) for s, e in part.times]
        flags += part.word_flags
        for name, model_spans in part.spans.items():
            spans.setdefault(name, []).extend(_shift(x, offset) for x in model_spans)
    stats_list = [p.stats for _, p in parts]
    counts = ("n_words", "n_both", "n_disagree", "n_single", "n_interpolated", "n_long_word", "n_low_score",
              "n_second_aligner_chosen")
    stats = {k: sum(s.get(k, 0) for s in stats_list) for k in counts}
    for k in ("median_offset_start", "median_offset_end"):
        stats[k] = round(statistics.median(s[k] for s in stats_list), 3) if stats_list else 0.0
    for k in ("mean_abs_diff_start", "mean_abs_diff_end"):
        weighted = [(s[k], s["n_both"]) for s in stats_list if s[k] is not None and s["n_both"]]
        stats[k] = round(sum(v * n for v, n in weighted) / sum(n for _, n in weighted), 3) if weighted else None
    maxima = [s["max_abs_diff"] for s in stats_list if s["max_abs_diff"] is not None]
    stats["max_abs_diff"] = max(maxima) if maxima else None
    stats["n_segments"] = len(parts)
    return Alignment(words=list(words), times=times, word_flags=flags, stats=stats, spans=spans,
                     asr_text=asr_text, asr_model=asr_model,
                     asr_roman=" ".join(p.asr_roman for _, p in parts),
                     romanized=[r for _, p in parts for r in p.romanized], duration=duration)
