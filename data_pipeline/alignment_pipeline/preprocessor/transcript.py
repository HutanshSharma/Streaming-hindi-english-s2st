# Read and write data/transcript/<id>.txt.
#
# Format (UTF-8). Everything except the Hindi lines is optional:
#
#     # comment lines start with '#'
#     title: A wardrobe ordered and still not delivered
#     speaker: spk-017
#
#     HINDI
#     जी नमस्ते, मैं सौरभ सेठी बोल रहा हूँ …
#     ट्रैकिंग नंबर ZW, 4281, 18308 है …
#     HINGLISH
#     Ji namaste, main Saurabh Sethi bol raha hoon …
#     Tracking number zed dablyoo, four two eight one, …
#     ENGLISH
#     Hello, this is Saurabh Sethi …
#     The tracking number is ZW, 4281, 18308 …
#
# - One sentence per line; line i of every section is the same sentence.
# - A file without section headers is read as Hindi lines only.
# - Header keys (before the first section): title, speaker, corpus, source_file,
#   translation_method, origin, speech, punctuation, translation_issues, translation_unclear.
#   Unknown keys are an error, so a typo cannot pass silently.
# - punctuation and translation_issues are written by feeding_engine/prepare_text.py. While a
#   translation_issues line is there, the pipeline holds the clip back: fix the ENGLISH line it
#   names and delete the header line. translation_unclear names the sentences whose translator
#   was unsure of a word (written when translations are imported from outside this code); it is a note for reviewers (QA flag, review.csv), the clip is not held back.
# - speech: none | unintelligible marks a clip with no transcribable speech; it may have no
#   Hindi lines, and its record gets empty sentences and hi_words (what Sarvam accepts).
#
# Clips stitched from several source recordings add a SEGMENTS section, one line per piece
# in playback order (feeding_engine/import_stitched.py writes it):
#
#     SEGMENTS
#     0.0 1.695 5 | 5348024557974377_chunk_14.flac 0.0 1.695
#     1.905 16.178 40 | 5348024557974377_chunk_15.flac 0.0 14.273
#
#     clip start, clip end, number of Hindi words spoken in it | source file, start, end in it
#
# Words are counted over the whole Hindi text in order, so punctuation and line breaks can
# change freely; the words cannot. The aligner places each piece's words inside that piece,
# so no word falls in a stitched pause, and the record's source lists every piece.
import os
import re
from dataclasses import dataclass, field

from preprocessor.numbers import spell_out
from preprocessor.text import DEVANAGARI_RE, clean_line, ensure_final_punct, has_figures, tokenize

HEADER_KEYS = ("title", "speaker", "corpus", "source_file", "translation_method", "origin", "speech",
               "punctuation", "translation_issues", "translation_unclear")
HEADER_RE = re.compile(r"^([a-z_]+)\s*:\s*(.*)$")
SECTIONS = {"HINDI": "hindi", "HINGLISH": "hinglish", "ENGLISH": "english", "SEGMENTS": "segments"}
NO_SPEECH = ("none", "unintelligible")
SEGMENT_RE = re.compile(r"^(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)\s+(\d+)\s*\|\s*(\S+)\s+(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)$")


@dataclass
class Transcript:
    clip_id: str
    hindi: list                      # raw Hindi lines, one per sentence (may contain figures)
    english: list = field(default_factory=list)
    hinglish: list = field(default_factory=list)
    header: dict = field(default_factory=dict)
    path: str = ""
    segments: list = field(default_factory=list)   # [{start, end, n_words, source_file, source_start, source_end}]

    @property
    def has_speech(self):
        return self.header.get("speech", "").lower() not in NO_SPEECH


# 'HINDI' -> 'hindi', 'ENGLISH (reference translation)' -> 'english'; None for any other line.
# Upper case only, so a sentence starting with "Hindi" or "English" is not mistaken for a header.
def _section_of(line):
    for title, name in SECTIONS.items():
        if line == title or line.startswith(title + " ("):
            return name
    return None


def read_transcript(path):
    clip_id = os.path.splitext(os.path.basename(path))[0]
    header, sections, current, seen_section = {}, {"hindi": [], "hinglish": [], "english": [], "segments": []}, None, False
    with open(path, encoding="utf-8-sig") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or set(line) <= set("-=*"):
                continue
            name = _section_of(line)
            if name:
                current, seen_section = name, True
                continue
            match = HEADER_RE.match(line)
            if not seen_section and match and match.group(1) in HEADER_KEYS:
                header[match.group(1)] = match.group(2).strip()
                continue
            if not seen_section and match and match.group(1).isascii() and not DEVANAGARI_RE.search(line):
                raise ValueError(f"{path}: unknown header key {match.group(1)!r} (allowed: {', '.join(HEADER_KEYS)})")
            sections[current or "hindi"].append(line)
    t = Transcript(clip_id, sections["hindi"], sections["english"], sections["hinglish"], header, path,
                   [_segment(path, line) for line in sections["segments"]])
    if not t.has_speech:
        if t.hindi:
            raise ValueError(f"{path}: speech: {header['speech']} but the file has Hindi lines")
        return t
    if not t.hindi:
        raise ValueError(f"{path}: no Hindi lines")
    for name in ("english", "hinglish"):
        lines = getattr(t, name)
        if lines and len(lines) != len(t.hindi):
            raise ValueError(f"{path}: {len(t.hindi)} Hindi lines but {len(lines)} {name} lines")
    return t


def _segment(path, line):
    m = SEGMENT_RE.match(line)
    if not m:
        raise ValueError(f"{path}: bad SEGMENTS line {line!r} (want: start end words | source_file start end)")
    start, end, n_words, source_file, source_start, source_end = m.groups()
    segment = {"start": float(start), "end": float(end), "n_words": int(n_words), "source_file": source_file,
               "source_start": float(source_start), "source_end": float(source_end)}
    if not segment["start"] < segment["end"] or not segment["source_start"] < segment["source_end"]:
        raise ValueError(f"{path}: SEGMENTS line with an empty interval: {line!r}")
    return segment


# Times are written with repr, so they read back as exactly the same numbers: the record's
# source must match the build it came from to the last digit (it is how hours are counted).
def segment_line(segment):
    return (f"{float(segment['start'])!r} {float(segment['end'])!r} {segment['n_words']} | {segment['source_file']} "
            f"{float(segment['source_start'])!r} {float(segment['source_end'])!r}")


# Write a transcript file in the format above (used by the importers and text steps).
def write_transcript(path, hindi, english=None, hinglish=None, header=None, segments=None):
    lines = [f"{k}: {v}" for k, v in (header or {}).items() if v not in (None, "")]
    for title, body in (("HINDI", hindi), ("HINGLISH", hinglish), ("ENGLISH", english),
                        ("SEGMENTS", [segment_line(s) for s in segments or []])):
        if body:
            lines += ["", title] + list(body)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines).lstrip("\n") + "\n")


# The Hindi lines as they go into hi_text: figures spelled out, normalised,
# ending in sentence punctuation.
#
# readings: {line index: ["en"|"hi", ...]} for lines whose figures the speaker
# read with Hindi digit names. Returns (sentences, spelled_out_flags).
def hindi_sentences(transcript, readings=None):
    sentences, spelled = [], []
    readings = readings or {}
    for i, line in enumerate(transcript.hindi):
        text, changed = spell_out(line, readings.get(i))
        text = ensure_final_punct(clean_line(text))
        if has_figures(text):
            raise ValueError(f"{transcript.clip_id}: figures or Latin letters survived: {text}")
        for word in tokenize(text):
            if not DEVANAGARI_RE.search(word):
                raise ValueError(f"{transcript.clip_id}: word without Devanagari letters {word!r} in: {text}")
        sentences.append(text)
        spelled.append(changed)
    return sentences, spelled
