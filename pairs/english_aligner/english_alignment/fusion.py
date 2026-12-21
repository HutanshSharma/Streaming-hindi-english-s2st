"""Fuse two aligners' word spans into one ordered list of word times.

Rules (why: docs/design_decisions.md, "Fusing the two aligners"):
1. Remove the clip's median offset between the two aligners before comparing,
   so a systematic shift between two models is not counted as disagreement.
2. Agree within `tolerance`: keep the earlier start and the later end. CTC spans
   sit inside the spoken word, so the wider span is closer to the truth.
3. Disagree: keep the primary aligner's span and flag the word, unless the audio shows the primary
   is in a pause: for a run of disagreeing words in a row, when the primary's spans hold at least
   `switch_margin` (0.4) more silent frames than the secondary's, the run takes the secondary's
   spans (flag "second_aligner_chosen"). Silence is judged against the clip's own loudness
   (silent_frames); a clip too noisy to judge keeps the primary. A whole run switches, so a stretched
   primary word cannot overlap secondary words placed beside it.
4. Placed by one aligner only: use it and flag the word.
5. Placed by neither: share the gap between the placed neighbours, flag the word.
6. Force the dataset rules: ordered, non-overlapping, >= 1 ms each,
   inside the clip, whole milliseconds.

Same as the Part A Hindi fusion (data_pipeline/alignment_pipeline/wordalignment/fusion.py) except that its rule 7,
the edge calibration (ends +30 ms, starts -10 ms), is removed: the times are the aligners' own.
"""
import math
import statistics

import numpy as np

FRAME_S = 0.02             # loudness frames, as long as the aligners' frames
SILENT_SHARE = 0.35        # a frame is silent below the clip's 5th percentile + 35 % of the way to its 95th
MIN_RANGE_DB = 18.0        # less than this between the clip's quiet and loud frames: too noisy to judge
SWITCH_MARGIN = 0.4        # a disagreeing run switches aligner when its silent share is this much lower there


def silent_frames(wave, sample_rate, frame_s=FRAME_S):
    """One bool per frame of the clip, True where it is quiet for this clip (its own floor and speech
    level, so a loud and a soft recording are judged alike); None when the clip is too noisy to tell."""
    hop = int(round(frame_s * sample_rate))
    n = len(wave) // hop
    if n < 10:
        return None
    x = np.asarray(wave[:n * hop], dtype=np.float64).reshape(n, hop)
    db = 10 * np.log10((x ** 2).mean(axis=1) + 1e-12)
    p5, p95 = np.percentile(db, 5), np.percentile(db, 95)
    if p95 - p5 < MIN_RANGE_DB:
        return None
    return db < p5 + SILENT_SHARE * (p95 - p5)


def _silent_share(spans, silent, frame_s):
    """Share of the frames inside these spans that are silent (frames past the clip's end count as silent)."""
    total = quiet = 0
    for x in spans:
        a = int(round(x.start / frame_s))
        b = max(int(round(x.end / frame_s)), a + 1)
        inside = silent[a:b]
        total += b - a
        quiet += int(inside.sum()) + (b - a - len(inside))
    return quiet / total if total else 0.0


def fuse(primary, secondary, clip_duration, tolerance=0.08, min_word_s=0.02, long_word_s=1.5, low_score=0.1,
         silent=None, frame_s=FRAME_S, switch_margin=SWITCH_MARGIN):
    """primary / secondary: one WordSpan or None per word.
    silent: silent_frames() of the audio the spans were measured on (None: never switch aligner);
    switch_margin=None never switches either.
    Returns (times [(start, end)], flags [[str]] per word, stats dict)."""
    assert len(primary) == len(secondary)
    both = [(a, b) for a, b in zip(primary, secondary) if a and b]
    offset_start = statistics.median(b.start - a.start for a, b in both) if both else 0.0
    offset_end = statistics.median(b.end - a.end for a, b in both) if both else 0.0

    times, flags, diff_start, diff_end = [], [], [], []
    for a, b in zip(primary, secondary):
        word_flags = []
        if a and a.score < low_score and (b is None or b.score < low_score):
            word_flags.append("low_score")
        if a and b:
            diff_start.append(abs(b.start - a.start))
            diff_end.append(abs(b.end - a.end))
            agree = (abs(b.start - a.start - offset_start) <= tolerance
                     and abs(b.end - a.end - offset_end) <= tolerance)
            times.append((min(a.start, b.start), max(a.end, b.end)) if agree else (a.start, a.end))
            if not agree:
                word_flags.append("disagree")
        elif a or b:
            span = a or b
            times.append((span.start, span.end))
            word_flags.append("single_aligner")
        else:
            times.append(None)
            word_flags.append("interpolated")
        flags.append(word_flags)

    n_second = 0
    if silent is not None and switch_margin is not None:
        i = 0
        while i < len(flags):
            if "disagree" not in flags[i]:
                i += 1
                continue
            j = i
            while j < len(flags) and "disagree" in flags[j]:
                j += 1
            if (_silent_share(primary[i:j], silent, frame_s) - _silent_share(secondary[i:j], silent, frame_s)
                    >= switch_margin):
                for k in range(i, j):
                    times[k] = (secondary[k].start, secondary[k].end)
                    flags[k].append("second_aligner_chosen")
                n_second += j - i
            i = j

    _fill_unplaced(times, clip_duration)
    times = _enforce_rules(times, clip_duration, min_word_s)
    for word_flags, (s, e) in zip(flags, times):
        if e - s > long_word_s:
            word_flags.append("long_word")

    count = lambda name: sum(name in f for f in flags)     # noqa: E731
    stats = {
        "n_words": len(times), "n_both": len(both),
        "n_disagree": count("disagree"), "n_single": count("single_aligner"),
        "n_interpolated": count("interpolated"), "n_long_word": count("long_word"),
        "n_low_score": count("low_score"), "n_second_aligner_chosen": n_second,
        "median_offset_start": round(offset_start, 3), "median_offset_end": round(offset_end, 3),
        "mean_abs_diff_start": round(statistics.mean(diff_start), 3) if diff_start else None,
        "mean_abs_diff_end": round(statistics.mean(diff_end), 3) if diff_end else None,
        "max_abs_diff": round(max(diff_start + diff_end), 3) if diff_start else None,
    }
    return times, flags, stats


def _fill_unplaced(times, clip_duration):
    """Give every run of unplaced words equal shares of the gap between its placed neighbours."""
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        gap_start = times[i - 1][1] if i > 0 else 0.0
        gap_end = times[j][0] if j < len(times) else clip_duration
        width = max(gap_end - gap_start, 0.0) / (j - i)
        for k in range(i, j):
            times[k] = (gap_start + (k - i) * width, gap_start + (k - i + 1) * width)
        i = j


def _enforce_rules(times, clip_duration, min_word_s):
    """Ordered, non-overlapping, >= 1 ms each, inside [0, clip end], rounded to ms."""
    end_limit = math.floor(clip_duration * 1000) / 1000
    out, previous_end = [], 0.0
    for s, e in times:                                  # order, minimum length, clip end
        s = min(max(s, previous_end), end_limit)
        e = min(max(e, s + min_word_s), end_limit)
        out.append([round(s, 3), round(e, 3)])
        previous_end = e
    previous_end = 0.0                                  # rounding may have re-created overlaps
    for t in out:
        t[0] = max(t[0], previous_end)
        t[1] = max(t[1], round(t[0] + 0.001, 3))
        previous_end = t[1]
    limit = end_limit                                   # words squeezed at the end keep 1 ms each
    for t in reversed(out):
        t[1] = min(t[1], limit)
        t[0] = min(t[0], round(t[1] - 0.001, 3))
        limit = t[0]
    return [(max(s, 0.0), e) for s, e in out]
