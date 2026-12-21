"""Build the training pairs: one English target track per Part A record.

The English of a record is a set of Bulbul clips, one per sentence. This
script places them on the timeline of the record's Hindi audio, following the
sentence-level alignment of Hibiki-Zero (arXiv 2602.11072, section 3.2.1):

  * English sentence i starts delta_i after Hindi sentence i starts, and never
    before the previous English sentence has ended. delta_i is drawn uniformly
    either from MIN to MAX seconds (--delay-seconds, used to match the measured
    lag of the base checkpoint) or from 0 to delta_max x (length of Hindi
    sentence i) (--delta-max, the paper's rule);
  * a silence drawn uniformly from 0 to pause_max is inserted in the natural
    pause after an English word that ends with , ; or :
  * if the English sentence would end more than max_end_lag after its Hindi
    sentence, the inserted silences are shrunk (speech is never cut);
  * the English word times are moved to their new positions.

Output, under --out:
    en_tracks/NNN/<record>_en.wav   mono 16-bit 24 kHz, same timeline as the Hindi audio
    pairs_manifest.jsonl            one row per record: record id, Hindi audio, English track,
                                    target text, Bulbul settings, placement and word times
    skipped.jsonl                   records left out, with the reason
    build_info.json                 settings, counts and timing statistics

The result depends only on the inputs, the settings and --seed.

usage:
    python build_pairs.py --manifest manifest.jsonl --pairs pairs.jsonl \
        --alignment alignment.jsonl --bulbul-zip english_speech.zip --out train_pairs
"""
import argparse
import hashlib
import io
import json
import os
import random
import sys
import wave
import zipfile

SR = 24000
PAUSE_MARKS = ",;:"
CLOSERS = "\"')]”’"


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def read_ids(path):
    if not path:
        return set()
    with open(path, encoding="utf-8") as f:
        return {line.strip() for line in f if line.strip()}


class Clips:
    """Reads Bulbul clips from a folder or straight from the zip."""

    def __init__(self, root=None, zip_path=None, probe=None):
        self.root, self.zip, self.prefix = root, None, ""
        if zip_path:
            self.zip = zipfile.ZipFile(zip_path)
            names = self.zip.namelist()
            hit = next((n for n in names if n.endswith(probe)), None) if probe else None
            if hit is None:
                raise SystemExit(f"{zip_path}: cannot find {probe} inside the zip")
            self.prefix = hit[: len(hit) - len(probe)]

    def read(self, rel):
        if self.zip:
            data = self.zip.read(self.prefix + rel)
        else:
            with open(os.path.join(self.root, rel), "rb") as f:
                data = f.read()
        with wave.open(io.BytesIO(data)) as w:
            if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (SR, 1, 2):
                raise ValueError(f"{rel}: not mono 16-bit 24 kHz")
            pcm = w.readframes(w.getnframes())
        return pcm, hashlib.sha256(data).hexdigest()


def n_of(t):
    return int(round(t * SR))


def ends_with_pause_mark(word):
    w = word.rstrip(CLOSERS)
    return bool(w) and w[-1] in PAUSE_MARKS


def place_sentence(pcm, words, hi_start, hi_end, earliest, rng, a):
    """Return the placed audio and word times of one English sentence."""
    total = len(pcm) // 2
    lead = max(0, n_of(words[0]["start"] - a.keep_lead))
    tail = min(total, n_of(words[-1]["end"] + a.keep_tail))

    if a.delay_seconds:
        delta = rng.uniform(a.delay_seconds[0], a.delay_seconds[1])
    else:
        delta = rng.uniform(0.0, a.delta_max * max(0.0, hi_end - hi_start))
    start = max(n_of(hi_start + delta), earliest)

    cuts = []  # [index of the word before the cut, cut position, silence in samples]
    for j in range(len(words) - 1):
        gap = words[j + 1]["start"] - words[j]["end"]
        if ends_with_pause_mark(words[j]["word"]) and gap >= a.min_cut_gap:
            cut = n_of((words[j]["end"] + words[j + 1]["start"]) / 2)
            if lead < cut < tail:
                cuts.append([j, cut, n_of(rng.uniform(0.0, a.pause_max))])

    speech = tail - lead
    wanted = sum(c[2] for c in cuts)
    if wanted and a.max_end_lag is not None:
        room = n_of(hi_end + a.max_end_lag) - start - speech
        if room < wanted:
            scale = max(0, room) / wanted
            for c in cuts:
                c[2] = int(c[2] * scale)

    out = bytearray()
    pos = lead
    for _, cut, silence in cuts:
        out += pcm[pos * 2 : cut * 2]
        out += bytes(silence * 2)
        pos = cut
    out += pcm[pos * 2 : tail * 2]

    placed = []
    for k, w in enumerate(words):
        shift = (start - lead + sum(c[2] for c in cuts if c[0] < k)) / SR
        placed.append({"word": w["word"], "start": round(w["start"] + shift, 3), "end": round(w["end"] + shift, 3)})

    return {
        "pcm": bytes(out),
        "start": start,
        "end": start + len(out) // 2,
        "delta": round(delta, 3),
        "pauses": [{"after_word": c[0], "seconds": round(c[2] / SR, 3)} for c in cuts if c[2] > 0],
        "words": placed,
    }


def build_record(rec, pairs, align, clips, a):
    """Return (manifest row, track bytes) or raise ValueError with the reason."""
    rng = random.Random(f"{a.seed}:{rec['id']}")
    track = bytearray()
    earliest = 0
    sentences = []
    settings = None
    for i, s in enumerate(rec["sentences"]):
        pair = pairs.get((rec["id"], i))
        al = align.get((rec["id"], i))
        if pair is None:
            raise ValueError(f"sentence {i}: no Bulbul clip")
        if al is None:
            raise ValueError(f"sentence {i}: no alignment")
        if pair["target_text"] != s["en_text"]:
            raise ValueError(f"sentence {i}: Bulbul text differs from the dataset's English")
        words = al.get("words") or []
        if [w["word"] for w in words] != s["en_text"].split():
            raise ValueError(f"sentence {i}: aligned words differ from the text")
        if settings is None:
            settings = pair["bulbul"]
        elif settings != pair["bulbul"]:
            raise ValueError(f"sentence {i}: Bulbul settings differ inside the record")
        if a.dry_run:  # timing only: a silent clip of the listed length stands in for the audio
            pcm, sha = bytes(n_of(pair["seconds"]) * 2), pair.get("sha256")
        else:
            pcm, sha = clips.read(pair["audio"])
            if pair.get("sha256") and sha != pair["sha256"]:
                raise ValueError(f"sentence {i}: clip does not match its sha256")

        p = place_sentence(pcm, words, s["hi_start"], s["hi_end"], earliest, rng, a)
        track += bytes((p["start"] - len(track) // 2) * 2)
        track += p["pcm"]
        earliest = p["end"] + n_of(a.min_gap)
        sentences.append({
            "sentence": i,
            "target_text": s["en_text"],
            "clip": pair["audio"],
            "clip_sha256": sha,
            "hi_start": s["hi_start"],
            "hi_end": s["hi_end"],
            "en_start": round(p["start"] / SR, 3),
            "en_end": round(p["end"] / SR, 3),
            "delta": p["delta"],
            "pauses": p["pauses"],
            "words": p["words"],
        })

    speech_end = len(track) // 2
    hi_n = n_of(rec["duration"])
    if speech_end < hi_n:
        track += bytes((hi_n - speech_end) * 2)

    prev = 0.0
    for s in sentences:
        for w in s["words"]:
            if w["start"] < prev - 1e-9 or w["end"] < w["start"] or w["end"] > len(track) / 2 / SR + 0.002:
                raise ValueError(f"sentence {s['sentence']}: word times not ordered or outside the track")
            prev = w["end"]

    sub = rec["id"].split("-")[-1][:3]
    row = {
        "record_id": rec["id"],
        "hi_audio": rec["audio"],
        "hi_duration": rec["duration"],
        "en_track": f"en_tracks/{sub}/{rec['id']}_en.wav",
        "en_duration": round(len(track) / 2 / SR, 3),
        "en_speech_end": round(speech_end / SR, 3),
        "bulbul": settings,
        "sentences": sentences,
    }
    return row, bytes(track)


def pct(values, q):
    if not values:
        return None
    v = sorted(values)
    return round(v[min(len(v) - 1, int(q * len(v)))], 3)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, help="final Part A manifest.jsonl")
    p.add_argument("--pairs", required=True, help="pairs.jsonl written by the Bulbul run")
    p.add_argument("--alignment", required=True, help="English word alignment, one JSON row per clip")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--bulbul-root", help="folder that holds the Bulbul audio/ folder")
    g.add_argument("--bulbul-zip", help="zip that holds the Bulbul audio/ folder")
    g.add_argument("--dry-run", action="store_true",
                   help="read no audio and write no tracks: only the manifest and the timing statistics")
    p.add_argument("--out", required=True)
    p.add_argument("--exclude", help="text file of record ids to leave out (the held-out evaluation set)")
    p.add_argument("--only", help="text file of record ids to build (for tests)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--delta-max", type=float, default=0.5, help="largest start delay, as a share of the Hindi sentence length")
    p.add_argument("--delay-seconds", type=float, nargs=2, metavar=("MIN", "MAX"), default=None,
                   help="start delay drawn uniformly from MIN to MAX seconds after the Hindi sentence starts; "
                        "when given, it replaces --delta-max")
    p.add_argument("--pause-max", type=float, default=2.0, help="largest silence inserted after , ; : (seconds)")
    p.add_argument("--max-end-lag", type=float, default=4.0, help="inserted silences shrink so that an English sentence ends at most this long after its Hindi sentence (seconds); negative turns the limit off")
    p.add_argument("--min-gap", type=float, default=0.2, help="silence between two English sentences (seconds)")
    p.add_argument("--min-cut-gap", type=float, default=0.04, help="smallest natural pause in which a silence may be inserted (seconds)")
    p.add_argument("--keep-lead", type=float, default=0.05, help="audio kept before the first word of a clip (seconds)")
    p.add_argument("--keep-tail", type=float, default=0.15, help="audio kept after the last word of a clip (seconds)")
    a = p.parse_args()
    if a.max_end_lag is not None and a.max_end_lag < 0:
        a.max_end_lag = None
    if a.delay_seconds and not 0 <= a.delay_seconds[0] <= a.delay_seconds[1]:
        raise SystemExit("--delay-seconds needs 0 <= MIN <= MAX")

    pairs = {(r["record_id"], int(r["sentence"])): r for r in read_jsonl(a.pairs)}
    align = {(r["record_id"], int(r["sentence"])): r for r in read_jsonl(a.alignment)}
    exclude, only = read_ids(a.exclude), read_ids(a.only)
    probe = next(iter(pairs.values()))["audio"]
    clips = None if a.dry_run else Clips(root=a.bulbul_root, zip_path=a.bulbul_zip, probe=probe)

    os.makedirs(a.out, exist_ok=True)
    built = skipped = held_out = 0
    end_lags, sentence_lags, start_lags = [], [], []
    hi_hours = en_hours = 0.0
    tmp = os.path.join(a.out, "pairs_manifest.jsonl.tmp")
    with open(tmp, "w", encoding="utf-8") as fm, \
            open(os.path.join(a.out, "skipped.jsonl"), "w", encoding="utf-8") as fs:
        for rec in read_jsonl(a.manifest):
            if only and rec["id"] not in only:
                continue
            if rec["id"] in exclude:
                held_out += 1
                continue
            try:
                row, track = build_record(rec, pairs, align, clips, a)
            except (ValueError, KeyError) as e:
                skipped += 1
                fs.write(json.dumps({"record_id": rec["id"], "reason": str(e)}, ensure_ascii=False) + "\n")
                continue
            if not a.dry_run:
                path = os.path.join(a.out, row["en_track"])
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with wave.open(path, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(SR)
                    w.writeframes(track)
            fm.write(json.dumps(row, ensure_ascii=False) + "\n")
            built += 1
            hi_hours += row["hi_duration"] / 3600
            en_hours += row["en_duration"] / 3600
            end_lags.append(row["en_speech_end"] - row["hi_duration"])
            for s in row["sentences"]:
                sentence_lags.append(s["en_end"] - s["hi_end"])
                start_lags.append(s["en_start"] - s["hi_start"])
            if built % 500 == 0:
                print(f"{built} records built", flush=True)
    os.replace(tmp, os.path.join(a.out, "pairs_manifest.jsonl"))

    info = {
        "settings": {k: getattr(a, k) for k in ("seed", "delay_seconds", "delta_max", "pause_max", "max_end_lag", "min_gap", "min_cut_gap", "keep_lead", "keep_tail")},
        "records_built": built,
        "records_skipped": skipped,
        "records_held_out": held_out,
        "hindi_hours": round(hi_hours, 2),
        "track_hours": round(en_hours, 2),
        "seconds_english_starts_after_its_hindi_sentence_starts": {"median": pct(start_lags, 0.5), "p90": pct(start_lags, 0.9)},
        "seconds_english_ends_after_its_hindi_sentence_ends": {"median": pct(sentence_lags, 0.5), "p90": pct(sentence_lags, 0.9), "max": pct(sentence_lags, 1.0)},
        "seconds_english_ends_after_the_hindi_audio_ends": {"median": pct(end_lags, 0.5), "p90": pct(end_lags, 0.9), "max": pct(end_lags, 1.0)},
    }
    with open(os.path.join(a.out, "build_info.json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info, indent=1))
    sys.exit(0 if skipped == 0 else 2)


if __name__ == "__main__":
    main()
