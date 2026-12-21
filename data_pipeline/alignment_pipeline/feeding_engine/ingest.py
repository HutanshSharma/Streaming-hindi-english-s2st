# Find the clips to process.
#
#     data/audio/<id>.<any audio extension>     the recording
#     data/transcript/<id>.txt                  its transcript (format: preprocessor/transcript.py)
#
# A clip is the pair with the same <id>. Anything unpaired, or an id with two
# audio files, is reported and skipped rather than guessed.
import os
from collections import defaultdict
from dataclasses import dataclass

AUDIO_EXTENSIONS = {".wav", ".flac", ".mp3", ".mp4", ".m4a", ".aac", ".ogg", ".opus", ".webm", ".amr", ".3gp", ".wma"}


@dataclass
class ClipInput:
    clip_id: str
    audio_path: str
    transcript_path: str


# Returns (clips sorted by id, problems {kind: [ids]}).
def discover(data_dir, ids=None):
    audio_dir, transcript_dir = os.path.join(data_dir, "audio"), os.path.join(data_dir, "transcript")
    for folder in (audio_dir, transcript_dir):
        if not os.path.isdir(folder):
            raise SystemExit(f"missing folder {folder}: expected {data_dir}/audio and {data_dir}/transcript")

    audio = defaultdict(list)
    for name in os.listdir(audio_dir):
        stem, ext = os.path.splitext(name)
        if ext.lower() in AUDIO_EXTENSIONS:
            audio[stem].append(os.path.join(audio_dir, name))
    transcripts = {os.path.splitext(n)[0]: os.path.join(transcript_dir, n)
                   for n in os.listdir(transcript_dir) if n.lower().endswith(".txt")}

    wanted = set(ids) if ids else None
    problems = {
        "audio_without_transcript": sorted(set(audio) - set(transcripts)),
        "transcript_without_audio": sorted(set(transcripts) - set(audio)),
        "several_audio_files": sorted(k for k, v in audio.items() if len(v) > 1),
    }
    clips = [ClipInput(clip_id, audio[clip_id][0], transcripts[clip_id])
             for clip_id in sorted(set(audio) & set(transcripts))
             if len(audio[clip_id]) == 1 and (wanted is None or clip_id in wanted)]
    return clips, {k: v for k, v in problems.items() if v}


# Optional CSV 'clip id,speaker id'. Lines starting with '#' are ignored.
def load_speaker_map(path):
    speakers = {}
    if path and os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                parts = [p.strip() for p in line.split(",")]
                if len(parts) >= 2 and parts[0] and not parts[0].startswith("#"):
                    speakers[parts[0]] = parts[1]
    return speakers
