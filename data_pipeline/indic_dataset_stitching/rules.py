"""The accept and reject rules, shared by gate.py and build.py so both make identical decisions."""
import numpy as np

import config as C

G = C.GATE


def chunk_reject(c, m, cat, speaker=True):
    """Why a chunk cannot be used, or None. Clips with no speech on purpose skip the speech checks."""
    if m is None:
        return "not_measured"
    if "error" in m:
        return "duplicate_audio" if m["error"] == "duplicate" else "decode_error"
    if m["dur_error"] > G["dur_tolerance_s"]:
        return "duration_mismatch"
    if m["clipped"] > G["max_clipped_share"]:
        return "clipped"
    if cat in ("unintelligible", "no_speech"):
        return None
    if m["speech_db"] < G["min_speech_dbfs"]:
        return "too_quiet"
    if m["snr_db"] < G["min_snr_db"]:
        return "low_snr"
    if m["vad_ratio"] < G["min_vad_ratio"]:
        return "little_speech_detected"
    speech_s = m["vad_ratio"] * m["samples"] / m["sr"]
    if speech_s >= 1.0:
        wps = c["n_words"] / speech_s
        if not G["wps_speech_range"][0] <= wps <= G["wps_speech_range"][1]:
            return "transcript_speech_mismatch"
    if speaker:
        if speech_s < G["speaker_min_s"]:
            return "too_short_to_verify_speaker"
        for key in ("spk_sim", "spk_sim_min_window"):
            if m.get(key) is not None and m[key] < G["speaker_min_sim"]:
                return "different_voice"
    return None


def join_break(a, b):
    """Why two neighbouring chunks should not be joined, or None."""
    if a["edge_end"] > G["edge_hot"] or b["edge_start"] > G["edge_hot"]:
        return "cut_mid_speech"
    if abs(a["speech_db"] - b["speech_db"]) > G["max_level_jump_db"]:
        return "level_jump"
    if a.get("noise_db") is not None and b.get("noise_db") is not None and abs(a["noise_db"] - b["noise_db"]) > G["max_floor_jump_db"]:
        return "background_change"
    lo, hi = sorted((a["hf_share"], b["hf_share"]))
    if lo < G["narrow_hf"] and hi > G["wide_hf"]:
        return "bandwidth_change"
    return None


def parts_of_run(run, gate, speaker=True, counters=None, log=None):
    """Splits a run into stretches of chunks that are usable and joinable. All decisions are logged."""
    rejects, breaks = counters if counters else ({}, {})
    parts, cur, prev = [], [], None
    for c in run["chunks"]:
        m = gate.get(c["path"])
        why = chunk_reject(c, m, run["cat"], speaker)
        if why:
            rejects[why] = rejects.get(why, 0) + 1
            if log is not None:
                log.append(dict(path=c["path"], category=run["cat"], reason=why, seconds=c["dur"]))
            if cur:
                parts.append(cur)
            cur, prev = [], None
            continue
        if prev is not None:
            brk = join_break(gate[prev["path"]], m)
            if brk:
                breaks[brk] = breaks.get(brk, 0) + 1
                parts.append(cur)
                cur = []
        cur.append(c)
        prev = c
    if cur:
        parts.append(cur)
    return parts


def trim_bounds(m, head=False, tail=False):
    """Sample range to keep. Long silence is shortened only on a side that meets a join, and never touches detected speech."""
    n, sr = m["samples"], m["sr"]
    keep = int(C.MAX_EDGE_SILENCE_S * sr)
    start, end = 0, n
    if m["vad"]:
        if head and m["vad"][0][0] > keep:
            start = m["vad"][0][0] - keep
        if tail and n - m["vad"][-1][1] > keep:
            end = m["vad"][-1][1] + keep
    return start, end


def join_metrics(y, a_end, b_start, sr):
    """Measures a finished join: loudness of the pause fill against nearby speech, and the largest sample jump against normal speech."""
    s, e = int(a_end * sr), int(b_start * sr)
    gap = y[s:e]
    around = np.concatenate([y[max(0, s - sr):s], y[e:e + sr]])

    def rms(x):
        return float(np.sqrt(np.mean(x**2)) + 1e-12)

    seam = y[max(0, s - 480):e + 480]
    normal = float(np.percentile(np.abs(np.diff(around)), 99.9)) + 1e-9
    return dict(fill_db=20 * float(np.log10(rms(gap) / rms(around))), click_ratio=float(np.abs(np.diff(seam)).max()) / normal)
