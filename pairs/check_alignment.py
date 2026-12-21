"""Check the English word alignment against the Bulbul pair list.

Every English target clip must have one alignment row whose words are the
words of the synthesised text, with times that are ordered, non-negative and
inside the clip (problem statement, Part B).

usage:
    python check_alignment.py --pairs pairs.jsonl --alignment alignment.jsonl --out report_dir

Exit code 0 when no blocking problem is found, 1 otherwise.
"""
import argparse
import collections
import csv
import json
import os
import sys

EPS = 0.011  # seconds; one rounding step of the times plus a little


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except json.JSONDecodeError as e:
                    raise SystemExit(f"{path}: line {n} is not valid JSON ({e})")


def check_row(row, pair, a):
    """Return (blocking, warnings): lists of (kind, detail)."""
    blocking, warnings = [], []
    words = row.get("words") or []
    dur = float(row.get("duration", row.get("seconds", 0.0)))

    if row.get("audio") != pair["audio"]:
        blocking.append(("audio_path", f"{row.get('audio')} != {pair['audio']}"))
    if abs(dur - float(pair["seconds"])) > 0.02:
        blocking.append(("duration", f"{dur} != {pair['seconds']}"))

    expected = pair["target_text"].split()
    got = [w.get("word", "") for w in words]
    if got != expected:
        if len(got) != len(expected):
            blocking.append(("word_count", f"{len(got)} aligned, {len(expected)} in the text"))
        else:
            i = next(k for k in range(len(got)) if got[k] != expected[k])
            blocking.append(("word_text", f"word {i}: {got[i]!r} != {expected[i]!r}"))

    prev_end = 0.0
    for i, w in enumerate(words):
        s, e = w.get("start"), w.get("end")
        if not isinstance(s, (int, float)) or not isinstance(e, (int, float)):
            blocking.append(("time_missing", f"word {i}"))
            continue
        if s < 0:
            blocking.append(("negative", f"word {i} starts at {s}"))
        if e < s:
            blocking.append(("end_before_start", f"word {i}: {s} to {e}"))
        elif e == s:
            warnings.append(("zero_length", f"word {i} at {s}"))
        if s < prev_end - 1e-9:
            blocking.append(("not_ordered", f"word {i} starts at {s}, previous ends at {prev_end}"))
        if e > dur + EPS:
            blocking.append(("outside_clip", f"word {i} ends at {e}, clip is {dur}"))
        if e - s > a.long_word:
            warnings.append(("long_word", f"word {i} {w.get('word')!r} lasts {e - s:.2f} s"))
        prev_end = max(prev_end, e)

    if words:
        if words[0]["start"] > a.edge_gap:
            warnings.append(("late_first_word", f"{words[0]['start']:.2f} s"))
        if dur - words[-1]["end"] > a.edge_gap:
            warnings.append(("early_last_word", f"{dur - words[-1]['end']:.2f} s of audio after it"))
    elif expected:
        blocking.append(("no_words", "empty word list"))

    sim = row.get("asr_similarity")
    if isinstance(sim, (int, float)) and sim < a.min_similarity:
        warnings.append(("low_asr_similarity", f"{sim:.3f}: {row.get('asr_text', '')[:120]}"))
    st = row.get("stats") or {}
    if st.get("n_interpolated"):
        warnings.append(("interpolated", f"{st['n_interpolated']} of {st.get('n_words')} words"))
    return blocking, warnings


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--pairs", required=True, help="pairs.jsonl written by the Bulbul run")
    p.add_argument("--alignment", required=True, help="aligner output, one JSON row per clip")
    p.add_argument("--out", required=True, help="folder for the report files")
    p.add_argument("--min-similarity", type=float, default=0.80)
    p.add_argument("--long-word", type=float, default=2.0, help="seconds")
    p.add_argument("--edge-gap", type=float, default=1.5, help="seconds of audio before the first or after the last word")
    a = p.parse_args()

    pairs = {}
    for r in read_jsonl(a.pairs):
        pairs[(r["record_id"], int(r["sentence"]))] = r

    os.makedirs(a.out, exist_ok=True)
    seen = set()
    counts = collections.Counter()
    stats = collections.Counter()
    rows_out = []
    n_rows = 0
    for row in read_jsonl(a.alignment):
        n_rows += 1
        key = (row.get("record_id"), int(row.get("sentence", -1)))
        if key in seen:
            counts["blocking:duplicate"] += 1
            rows_out.append((key[0], key[1], "blocking", "duplicate", ""))
            continue
        seen.add(key)
        pair = pairs.get(key)
        if pair is None:
            counts["blocking:not_in_pairs"] += 1
            rows_out.append((key[0], key[1], "blocking", "not_in_pairs", ""))
            continue
        blocking, warnings = check_row(row, pair, a)
        for kind, detail in blocking:
            counts["blocking:" + kind] += 1
            rows_out.append((key[0], key[1], "blocking", kind, detail))
        for kind, detail in warnings:
            counts["warning:" + kind] += 1
            rows_out.append((key[0], key[1], "warning", kind, detail))
        for k, v in (row.get("stats") or {}).items():
            if k.startswith("n_") and isinstance(v, int):
                stats[k] += v

    missing = sorted(set(pairs) - seen)
    for rid, s in missing:
        rows_out.append((rid, s, "blocking", "missing", ""))
    counts["blocking:missing"] += len(missing)

    with open(os.path.join(a.out, "alignment_problems.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "sentence", "level", "kind", "detail"])
        w.writerows(sorted(rows_out))

    n_block = sum(v for k, v in counts.items() if k.startswith("blocking:"))
    lines = [
        f"clips in pairs.jsonl:      {len(pairs)}",
        f"rows in the alignment:     {n_rows}",
        f"clips aligned:             {len(seen & set(pairs))}",
        f"blocking problems:         {n_block}",
    ]
    for k in sorted(counts):
        if counts[k]:
            lines.append(f"   {k:<32}{counts[k]}")
    if stats:
        lines.append("aligner totals: " + ", ".join(f"{k} {v}" for k, v in sorted(stats.items())))
    lines.append("RESULT: " + ("PASS" if n_block == 0 else "FAIL"))
    text = "\n".join(lines)
    with open(os.path.join(a.out, "alignment_check.txt"), "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print(text)
    sys.exit(0 if n_block == 0 else 1)


if __name__ == "__main__":
    main()
