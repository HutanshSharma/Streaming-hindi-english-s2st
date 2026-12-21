# Convert the raw team recordings to the dataset format with the alignment pipeline's own converter:
# mono, 16-bit PCM, 24 kHz WAV, one WAV per recording, named after it.
#
#     python convert_recordings.py --recordings <dataset>/sources/recordings/audio --pipeline <alignment_pipeline folder>
#         --out <new folder> [--workers 8]
#
# The recording <name>.<ext> (any format ffmpeg reads) becomes <out>/audio/<name>.wav through
# preprocessor.audio.convert: ffmpeg decode, channels averaged, soxr VHQ resampling, a peak above full scale scaled
# down, no metadata, so the same input always gives the same bytes. It is the conversion the alignment pipeline
# does itself for every clip; this script is for a rebuild that takes the pipeline's archived output instead of
# running it. A WAV that already exists and is valid is kept. A conversion log with the duration, source peak and
# gain of each clip goes to <out>/conversion_log.csv.

import argparse
import csv
import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

AUDIO = (".wav", ".mp3", ".m4a", ".aac", ".mpeg", ".mp4", ".ogg", ".opus", ".flac", ".webm", ".3gp", ".amr", ".wma")


def find_recordings(root):
    found = {}
    for folder, _, files in os.walk(root):
        for f in sorted(files):
            stem, ext = os.path.splitext(f)
            if ext.lower() in AUDIO:
                if stem in found:
                    raise SystemExit(f"two recordings named {stem}: {found[stem]} and {os.path.join(folder, f)}")
                found[stem] = os.path.join(folder, f)
    return found


def one(args):
    clip, src, wav, pipeline = args
    sys.path.insert(0, pipeline)
    from preprocessor.audio import convert, is_valid_wav
    import soundfile as sf
    try:
        if is_valid_wav(wav):
            info = {"source_peak": "", "gain_db": "", "reused": True}
        else:
            info = convert(src, wav)
            info["reused"] = False
        meta = sf.info(wav)
        return clip, src, wav, meta.frames / meta.samplerate, info, ""
    except Exception as e:                      # one bad file must not stop the rest
        return clip, src, wav, None, {}, repr(e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recordings", required=True, help="folder holding the raw recordings")
    ap.add_argument("--pipeline", required=True, help="the alignment_pipeline folder (holds preprocessor/)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()

    recordings = find_recordings(args.recordings)
    out_audio = os.path.join(args.out, "audio")
    os.makedirs(out_audio, exist_ok=True)
    jobs = [(clip, src, os.path.join(out_audio, clip + ".wav"), os.path.abspath(args.pipeline))
            for clip, src in sorted(recordings.items())]
    print(f"{len(jobs)} recordings -> {out_audio}", flush=True)
    rows, failed, done = [], [], 0
    with ProcessPoolExecutor(args.workers) as pool:
        for clip, src, wav, dur, info, err in (f.result() for f in as_completed([pool.submit(one, j) for j in jobs])):
            done += 1
            if err:
                failed.append((clip, src, err))
                print(f"  FAILED {clip}: {err}", flush=True)
            else:
                rows.append([clip, os.path.relpath(src, args.recordings), os.path.relpath(wav, args.out), f"{dur:.3f}",
                             info.get("source_peak", ""), info.get("gain_db", ""), "yes" if info.get("reused") else "no"])
            if done % 200 == 0:
                print(f"  {done}/{len(jobs)}", flush=True)
    rows.sort()
    with io.open(os.path.join(args.out, "conversion_log.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["clip", "source", "wav", "duration_s", "source_peak", "gain_db", "reused_existing"])
        w.writerows(rows)
        for clip, src, err in failed:
            w.writerow([clip, os.path.relpath(src, args.recordings), "", "", "", "", "FAILED: " + err])
    total = sum(float(r[3]) for r in rows)
    print(f"converted {len(rows)} ({total / 3600:.2f} h), failed {len(failed)}; log: {os.path.join(args.out, 'conversion_log.csv')}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
