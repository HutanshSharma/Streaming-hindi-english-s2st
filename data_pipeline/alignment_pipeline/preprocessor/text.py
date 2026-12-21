# Text helpers shared by every stage: normalising, tokenising, comparing.
#
# One tokeniser is used everywhere (transcript -> words -> hi_words -> validation),
# so the words that get timestamps are exactly the words the validator expects.
import re
import unicodedata

# Punctuation stripped from the edges of a word. The hyphen is deliberately not
# here: "आने-जाने" is spoken as one unit, so it stays one word.
EDGE_PUNCT = "।॥,?!;:\"'()[]{}…–—.“”‘’/%"
FINAL_PUNCT = ("।", "?", "!", "॥", ".", "…")
CLOSING_MARKS = "\"'’”)]}"

ASCII_DIGIT_RE = re.compile(r"[0-9]")
DEVANAGARI_DIGIT_RE = re.compile(r"[०-९]")
LATIN_RE = re.compile(r"[A-Za-z]")
DEVANAGARI_RE = re.compile(r"[ऀ-ॿ]")
WHITESPACE_RE = re.compile(r"\s+")
INVISIBLE_RE = re.compile(r"[​﻿]")                          # zero-width space, BOM
EDGE_JOINER_RE = re.compile(r"(?:(?<=\s)|^)[‌‍]+|[‌‍]+(?=\s|$)")


# Unicode NFC, so the same visible character is always the same code points.
def nfc(s):
    return unicodedata.normalize("NFC", s)


# NFC, no invisible characters, single spaces, no space before punctuation.
def clean_line(s):
    s = INVISIBLE_RE.sub("", nfc(s))
    s = WHITESPACE_RE.sub(" ", s).strip()
    s = EDGE_JOINER_RE.sub("", s)
    return re.sub(r"\s+([।॥,?!;:])", r"\1", s)


# Every sentence must end with sentence-final punctuation; add a danda if it doesn't.
def ensure_final_punct(s):
    return s if s.rstrip(CLOSING_MARKS).endswith(FINAL_PUNCT) else s + "।"


# Whitespace tokens with edge punctuation removed; empty tokens dropped.
def tokenize(line):
    words = (tok.strip(EDGE_PUNCT) for tok in line.split())
    return [w for w in words if w]


# True if the text still contains digits or Latin letters (not allowed in hi_text).
def has_figures(text):
    return bool(ASCII_DIGIT_RE.search(text) or DEVANAGARI_DIGIT_RE.search(text) or LATIN_RE.search(text))


# Lenient form for comparing two texts: no nukta, chandrabindu -> anusvara,
# no punctuation or format characters, single spaces. Spelling variants that
# sound the same then compare equal.
def fold(s):
    s = nfc(s).replace("़", "").replace("ँ", "ं")
    kept = []
    for c in s:
        category = unicodedata.category(c)
        if category.startswith("P"):
            kept.append(" ")
        elif category != "Cf":
            kept.append(c)
    return WHITESPACE_RE.sub(" ", "".join(kept)).strip()


# Edit distance between two sequences (strings or lists).
def levenshtein(a, b):
    if a == b:
        return 0
    if not a or not b:
        return len(a) or len(b)
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        current = [i]
        for j, y in enumerate(b, 1):
            current.append(min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + (x != y)))
        previous = current
    return previous[-1]


# 1 - normalised edit distance; 1.0 means identical.
def similarity(a, b):
    longest = max(len(a), len(b))
    return 1.0 if longest == 0 else 1.0 - levenshtein(a, b) / longest


# Similarity of two texts by characters, after folding and ignoring spaces.
def char_similarity(a, b):
    return similarity(fold(a).replace(" ", ""), fold(b).replace(" ", ""))
