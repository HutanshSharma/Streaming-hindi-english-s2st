# Quality flags: what a person should look at before a clip is trusted.
#
# The clip-level transcript check ("is the transcript what was said?") compares the
# transcript with what the checker ASR heard (character similarity after folding).
# Its threshold depends on the checker, because a weaker ASR scores correct
# transcripts lower (docs/benchmark.md, "Choosing the transcript checker"):
# - indic_conformer: 0.90. On the team's 180 recordings it holds back exactly the
#   two whose speaker said ज़ीरो where the script says शून्य, and nothing else.
# - hindi_w2v2: 0.85, the older checker; a higher threshold holds back too many
#   correct clips.
# MMS-based signals separate well on FLEURS but not on the team's recordings, where
# English words in Devanagari, digit names and phone audio lower MMS scores of
# correct transcripts. They are reported for information only.
#
# asr_failed (the ASR heard almost nothing) holds a clip back too: the transcript
# was not checked at all, so nobody knows whether it is right.
from preprocessor.text import fold, similarity

MIN_SIMILARITY = {"indic_conformer": 0.90, "hindi_w2v2": 0.85}
TRANSCRIPT_RULE = {"min_density": 3.0, "min_hindi_sim": MIN_SIMILARITY["indic_conformer"]}

# A word interval longer than this is flagged (word_too_long) for a listen; it does not hold the clip back. On the
# 100 h build 57 of the 101 intervals over 2 s were mostly silence (the aligner stretched a short word across a
# pause); on the second team drop 2 of 8 were long words said slowly and the other 6 one stretched word among
# about 110 well-timed ones. Holding a whole clip back for one word cost more than it saved (2026-11-09).
MAX_WORD_S = 2.0
# Flags that keep a record out of manifest.jsonl until someone has looked at it.
DEFAULT_EXCLUDE = ("asr_mismatch", "asr_failed", "unexpected_speech", "unaligned_words", "over_60s",
                   "missing_translation", "translation_issues",   # translation_unclear and word_too_long are notes
                   "speech_none", "speech_unintelligible")   # no-speech clips: empty sentences, nothing to translate;
                                                             # kept in excluded.jsonl, out of the upload (2026-11-08)


# Numbers the transcript check uses, plus informational ones.
def clip_features(hindi_text, alignment):
    mms_scores = [s.score if s else None for s in alignment.spans["mms"]]
    n = max(1, len(mms_scores))
    placed = [s for s in mms_scores if s is not None]
    return {
        "chars_per_s": round(len(alignment.asr_text.replace(" ", "")) / alignment.duration, 2) if alignment.duration else 0.0,
        "hindi_sim": round(similarity(fold(hindi_text).replace(" ", ""), fold(alignment.asr_text).replace(" ", "")), 3),
        "mms_sim": round(similarity("".join(alignment.romanized), alignment.asr_roman), 3),
        "flagged_word_frac": round(sum(1 for f in alignment.word_flags if {"disagree", "low_score"} & set(f)) / n, 3),
        "low_mms_word_frac": round(sum(1 for s in mms_scores if s is None or s < 0.3) / n, 3),
        "mean_mms_score": round(sum(placed) / len(placed), 3) if placed else 0.0,
    }


# None, "asr_failed" (the ASR produced almost nothing, so the check says nothing)
# or "asr_mismatch" (the transcript probably differs from the speech).
def transcript_flag(features, rule=None):
    rule = {**TRANSCRIPT_RULE, **(rule or {})}
    if features["chars_per_s"] < rule["min_density"]:
        return "asr_failed"
    if features["hindi_sim"] < rule["min_hindi_sim"]:
        return "asr_mismatch"
    return None


# Every flag for one clip, in a fixed order.
def clip_flags(features, alignment, audio_stats, figure_readings, digit_counts, duration, has_translation,
               rule=None, max_clip_s=60.0):
    flags = []
    transcript = transcript_flag(features, rule)
    if transcript:
        flags.append(transcript)
    stats = alignment.stats
    checks = [
        ("aligner_disagreement", stats["n_disagree"] > 0),
        ("unaligned_words", stats["n_interpolated"] > 0),
        ("long_word", stats["n_long_word"] > 0),
        ("low_score_words", stats["n_low_score"] > 0),
        ("over_60s", duration > max_clip_s),
        ("clipping", audio_stats["clipped_runs"] > 0),
        ("long_edge_silence", audio_stats["lead_silence_s"] > 3 or audio_stats["trail_silence_s"] > 3),
        ("digit_count_mismatch", any(a != b for a, b in digit_counts)),
        ("late_first_word", bool(alignment.times) and alignment.times[0][0] > 5),
        ("word_too_long", any(e - s > MAX_WORD_S for s, e in alignment.times)),
        ("hindi_digit_reading", any(r["chosen"] == "hi" for r in figure_readings)),
        ("missing_translation", not has_translation),
    ]
    return flags + [name for name, raised in checks if raised]
