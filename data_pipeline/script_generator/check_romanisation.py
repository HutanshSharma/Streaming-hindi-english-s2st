# Check that the Hinglish line really is the Hindi line in Latin letters.
#
# The two are kept side by side in the packs, so an edit to one and not the other
# would leave a speaker reading two different sentences. This catches that:
#
#   * the facts must appear in the same ORDER in both, not merely the same set
#   * the word counts must match
#   * the commas (where a speaker breathes) must match
#   * each word must sound like its Devanagari counterpart
#
# The last test is loose on purpose. Hindi here is full of English words written
# in Devanagari — फ़ोन, अकाउंट, कंप्लेंट — whose Hinglish is the English spelling,
# not a transliteration, so the comparison folds together the sounds that English
# and Hindi spell differently (f/ph, v/w, j/z, k/q, t/th, d/dh).
#
#     python check_romanisation.py            # the templates in packs/
#     python check_romanisation.py --corpus   # every generated sentence

import argparse
import io
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from generate import load_scenarios

# --------------------------------------------------------------------------
# A rough Devanagari to Latin transliteration, good enough to compare sounds
# --------------------------------------------------------------------------

_CONS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "व": "v", "श": "sh",
    "ष": "sh", "स": "s", "ह": "h",
    "क़": "q", "ख़": "kh", "ग़": "g", "ज़": "z", "ड़": "r",
    "ढ़": "rh", "फ़": "f",
}
_VOW = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऋ": "ri",
}
_MATRA = {
    "ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ृ": "ri",
}
_VIRAMA = "्"
_NASAL = {"ं": "n", "ँ": "n", "ः": "h"}
_NUKTA = "़"


# Devanagari word to a rough Latin spelling.
def translit(word):
    word = word.replace("‍", "").replace("‌", "")
    out = []
    i = 0
    while i < len(word):
        ch = word[i]
        nxt = word[i + 1] if i + 1 < len(word) else ""
        if nxt == _NUKTA and (ch + nxt) in _CONS:
            out.append(_CONS[ch + nxt])
            i += 2
            nxt = word[i] if i < len(word) else ""
            if nxt in _MATRA:
                out.append(_MATRA[nxt]); i += 1
            elif nxt == _VIRAMA:
                i += 1
            else:
                out.append("a")
            continue
        if ch in _CONS:
            out.append(_CONS[ch])
            i += 1
            nxt = word[i] if i < len(word) else ""
            if nxt in _MATRA:
                out.append(_MATRA[nxt]); i += 1
            elif nxt == _VIRAMA:
                i += 1
            else:
                out.append("a")
            continue
        if ch in _VOW:
            out.append(_VOW[ch]); i += 1; continue
        if ch in _NASAL:
            out.append(_NASAL[ch]); i += 1; continue
        i += 1
    return "".join(out)


# sounds English and Hindi spell differently, folded together
_FOLD = [("ph", "f"), ("kh", "k"), ("gh", "g"), ("jh", "j"), ("chh", "ch"),
         ("th", "t"), ("dh", "d"), ("bh", "b"), ("rh", "r"),
         # English spells one sound with a soft c where Devanagari writes स,
         # as in "policy" against पॉलिसी, so that c is an s and not a k.
         ("ce", "se"), ("ci", "si"), ("cy", "sy"),
         # Devanagari carries a य glide English leaves out: प्रीमियम / premium.
         ("iy", "i"),
         ("q", "k"), ("z", "j"), ("w", "v"), ("x", "ks"), ("c", "k")]


# Consonants only, with the easily-confused ones folded together.
def skeleton(s):
    s = s.lower()
    for a, b in _FOLD:
        s = s.replace(a, b)
    # English doubles a consonant where Devanagari writes one (office / ऑफ़िस)
    # and writes a vowel where Devanagari has the य glide (Raipur / रायपुर),
    # so neither doubling nor y survives into the comparison.
    s = re.sub(r"([bcdfghjklmnpqrstvwxz])+", r"", s)
    return re.sub(r"[aeiouyंः\s'\-\.]", "", s)


# Words a speaker says in English and the Hindi spells in Devanagari, where
# the two spellings cannot be heard as the same consonants: "वन" transliterates
# to "van" and the Hinglish writes "one", which is the same sound said twice.
# Digits read out in English are the common case; a few loanwords follow.
_ENGLISH_WORD = {
    "वन": "one", "टू": "two", "थ्री": "three", "फ़ोर": "four", "फोर": "four",
    "फ़ाइव": "five", "फाइव": "five", "सिक्स": "six", "सेवन": "seven",
    "एट": "eight", "नाइन": "nine", "ज़ीरो": "zero", "जीरो": "zero",
    "ओ": "oh", "डबल": "double",
    # Initialisms and loanwords whose two spellings share no consonants to
    # compare: the Hindi spells the letters out, English writes them.
    "एचआर": "hr", "एग्ज़ीक्यूटिव": "executive",
}


def sounds_alike(hi_word, rom_word):
    said = _ENGLISH_WORD.get(hi_word.strip("।?!,:;"))
    if said and said == rom_word.strip("।?!,:;").lower():
        return True
    a, b = skeleton(translit(hi_word)), skeleton(rom_word)
    if not a or not b:
        return True
    if a == b or a.startswith(b) or b.startswith(a):
        return True
    # allow one letter of slack, which covers spellings like "nahin"/"nahi"
    common = sum(1 for x, y in zip(a, b) if x == y)
    return common >= max(len(a), len(b)) - 1


STRICT = [False]
_SLOT = re.compile(r"\{(\w+)\}")
_SPLIT = re.compile(r"[\s,।?!—;:.]+")


_CODE_RUN = re.compile(r"[A-Za-z0-9]+")


# Stand a code left in the Hindi against the words that read it out.
#
# Some scripts leave a code as it is printed and let the Hinglish say how to
# pronounce it, so "LPC, 7601" faces "el pee see, seven six zero one".  Each
# character becomes one token, which makes the word counts line up; the token
# is the same placeholder a slot uses, so the sound check skips it rather
# than trying to hear "four" in "4".
#
# Only the Hindi side is passed through this.  Hindi templates are written in
# Devanagari throughout -- an English word a speaker says is spelled in
# Devanagari too -- so a run of Latin characters there is always one of these
# codes and never ordinary text.
def _spell_out(text):
    return _CODE_RUN.sub(
        lambda m: " ".join("\u0001" for _ in m.group(0)), text)


def words(text):
    return [w for w in _SPLIT.split(_SLOT.sub(" \u0001 ", text)) if w]


def problems_for(hi, rom):
    out = []

    if _SLOT.findall(hi) != _SLOT.findall(rom):
        out.append(f"facts in a different order: {_SLOT.findall(hi)} vs "
                   f"{_SLOT.findall(rom)}")

    if hi.count(",") != rom.count(","):
        out.append(f"commas differ (hi {hi.count(',')}, rom {rom.count(',')})")

    hi_end = hi.rstrip()[-1]
    rom_end = rom.rstrip()[-1]
    pair = {"।": ".", "?": "?", "!": "!"}
    if pair.get(hi_end) != rom_end:
        out.append(f"ends differently ({hi_end!r} vs {rom_end!r})")

    # Slots go to placeholders first: a slot name is Latin text too, and
    # spelling "{price}" out letter by letter would invent five words.
    hw, rw = words(_spell_out(_SLOT.sub(" \u0001 ", hi))), words(rom)
    if len(hw) != len(rw):
        out.append(f"word counts differ (hi {len(hw)}, rom {len(rw)})")
        return out

    off = [i for i, (h, r) in enumerate(zip(hw, rw))
           if h != "\u0001" and not sounds_alike(h, r)]
    if len(off) > (0 if STRICT[0] else max(2, 0.34 * len(hw))):
        pairs = ", ".join(f"{hw[i]}/{rw[i]}" for i in off[:4])
        out.append(f"{len(off)} of {len(hw)} words do not match: {pairs}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", action="store_true")
    ap.add_argument("--show", type=int, default=30)
    ap.add_argument("--strict", action="store_true",
                    help="flag a sentence if even one word does not match")
    args = ap.parse_args()
    STRICT[0] = args.strict

    flagged, n = [], 0
    for sc in load_scenarios():
        for li, line in enumerate(sc.lines):
            for vi, v in enumerate(line.variants):
                n += 1
                for p in problems_for(v.hi, v.rom):
                    flagged.append((f"{sc.id}|{li}|{vi}", p, v.hi, v.rom))

    print(f"templates checked   {n}")
    print(f"templates flagged   {len(set(f[0] for f in flagged))}")
    kinds = {}
    for _, p, _, _ in flagged:
        k = p.split(" (")[0].split(":")[0]
        kinds[k] = kinds.get(k, 0) + 1
    for k, c in sorted(kinds.items(), key=lambda x: -x[1]):
        print(f"  {c:4d}  {k}")
    print()
    for where, p, hi, rom in flagged[:args.show]:
        print(f"[{p}] {where}")
        print(f"   HI  {hi}")
        print(f"   ROM {rom}")

    if args.corpus:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "out", "scripts.jsonl")
        bad = total = 0
        for line in io.open(path, encoding="utf-8"):
            for s in json.loads(line)["sentences"]:
                total += 1
                if problems_for(s["hi"], s["rom"]):
                    bad += 1
        print()
        print(f"corpus sentences    {total}")
        print(f"corpus flagged      {bad}")


if __name__ == "__main__":
    main()
