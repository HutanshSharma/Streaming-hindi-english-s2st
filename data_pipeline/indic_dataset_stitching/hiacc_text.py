"""HiACC adult transcript handling: loading, prompt detection, tokenising and transliteration."""
import csv
import json
import os
import re
import unicodedata

LATIN = re.compile(r"[A-Za-z]")
HINDI = re.compile(r"[ऀ-ॿ]")
# Devanagari excluding the danda signs, so a word followed by a danda is not one token.
DEV = "\u0900-\u0963\u0966-\u097F\u200c\u200d"
TOKEN = re.compile(rf"[A-Za-z'’\-{DEV}]+")
LATIN_RUN = re.compile(r"[A-Za-z][A-Za-z'’\-]*")


def load(meta_dir):
    """Returns {wav_name: dict(text, split, dur)} for adult speakers. Rows missing a duration are skipped."""

    def rd(n):
        return open(os.path.join(meta_dir, n.replace("/", "__")), encoding="utf8", errors="replace")

    dur = {}
    for r in csv.DictReader(rd("Corpus/adult/metadata/sentence_stats.csv")):
        try:
            dur[r["audio"]] = float(r["duration_sec"])
        except (TypeError, ValueError):
            pass
    out = {}
    for split in ["train", "val", "test"]:
        for line in rd(f"Corpus/adult/transcription/combined_output_changed_{split}_output.txt"):
            if "," not in line:
                continue
            a, t = line.split(",", 1)
            a = a.strip()
            if a in dur:
                out[a] = dict(text=unicodedata.normalize("NFC", t.strip()), split=split, dur=dur[a])
    return out


def counts(text):
    toks = TOKEN.findall(text)
    latin = sum(1 for t in toks if LATIN.search(t))
    return latin, len(toks) - latin


def is_prompt(text):
    """A read-out interview prompt: English only, with a question mark or a known prompt opening."""
    latin, hindi = counts(text)
    if hindi or not latin:
        return False
    low = text.lower().strip()
    return "?" in low or low.startswith(("so the question", "tell me", "describe ", "can you ", "what ", "how ", "do you ", "would you "))


def tokens_needing_lexicon(text):
    return sorted({t.lower().replace("’", "'").strip("'-") for t in LATIN_RUN.findall(text)})


class Transliterator:
    """Deterministic lookup against the archived lexicon. Unknown words raise so nothing passes silently."""

    def __init__(self, path):
        self.lex = json.load(open(path, encoding="utf8"))

    def word(self, tok):
        key = tok.lower().replace("’", "'").strip("'-")
        if key in self.lex:
            return self.lex[key]
        if "-" in key:
            parts = [p for p in key.split("-") if p]
            if all(p in self.lex for p in parts):
                return " ".join(self.lex[p] for p in parts)
        raise KeyError(key)

    def text(self, text):
        """English runs become Devanagari; a run touching Devanagari gets a space so words stay separate."""
        out = LATIN_RUN.sub(lambda m: " " + self.word(m.group(0)) + " ", text)
        out = re.sub(r"[\"“”'‘’,;:()\-]+", " ", out)
        out = re.sub(r"\s+([?!.।])", lambda m: m.group(1), out)
        return unicodedata.normalize("NFC", re.sub(r"\s+", " ", out).strip())
