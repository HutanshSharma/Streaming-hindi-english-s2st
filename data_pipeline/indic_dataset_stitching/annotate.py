"""Marks stutters, fillers, repeats and exclamations in a verbatim Hindi transcript, for review and demos.

This reads the transcript only, so it can find what the transcriber wrote down and nothing else. The tags are for
display. They never go into hi_text, which must stay verbatim.
"""
import re
import unicodedata


def _nfc(words):
    return {unicodedata.normalize("NFC", w) for w in words}


FILLERS = _nfc(["अं", "अँ", "आं", "उं", "उम", "उम्म", "अम्म", "हम्म", "ऊं", "ऊँ", "एं", "अह"])
EXCLAMATIONS = _nfc(["अरे", "अरी", "वाह", "ओह", "ओहो", "आहा", "अहा", "आह", "उफ", "उफ़", "हाय", "शाबाश", "अजी", "ओए", "ओये", "छी", "वाओ"])
# Hindi doubles these words as normal grammar, so doubling them is not a disfluency.
NATURAL_DOUBLES = _nfc(["कभी", "धीरे", "अलग", "बड़े", "बड़ी", "छोटे", "छोटी", "जगह", "घर", "साथ", "तरह", "कहीं", "कोई", "कुछ", "क्या", "कौन", "जैसे",
                        "दूर", "पास", "रोज़", "रोज", "हर", "बार", "थोड़ा", "थोड़ी", "ज़रा", "जल्दी", "सुबह", "अपने", "अपनी", "नए", "नई", "बहुत", "खूब", "गरम", "ठीक",
                        "करते", "जाते", "आते", "होते", "चलते", "देखते", "कितने", "कितनी", "किस", "किन", "जितने", "क्यों", "कैसे", "कहाँ", "कहां"])
# Number words repeat because the number does ("double zero", an account number). Tagging them as disfluency would be wrong.
NUMBER_WORDS = _nfc(["शून्य", "ज़ीरो", "जीरो", "एक", "दो", "तीन", "चार", "पाँच", "पांच", "छह", "छः", "छ", "छै", "सात", "आठ", "नौ", "दस", "सौ", "हज़ार", "हजार", "लाख", "करोड़",
                     "वन", "टू", "थ्री", "फोर", "फाइव", "सिक्स", "सेवन", "ऐट", "एट", "नाइन", "डबल", "ट्रिपल"])
# Short words that often begin a longer, unrelated word, so "कर करके" alone is not evidence of a false start.
NOT_FALSE_START = _nfc(["कर", "हो", "जा", "आ", "ले", "दे", "कि", "की", "के", "का", "को", "से", "पर", "में", "वह", "वो", "तो", "जो", "सब", "इस", "उस", "और", "एक", "है", "हैं", "ने", "ही", "भी", "ना", "न"])
EDGE_PUNCT = "।॥?!.,;:\"'“”‘’()-"


def clean(tok):
    return unicodedata.normalize("NFC", tok.strip(EDGE_PUNCT))


def annotate(text, hiacc=False):
    """Returns a list of segments: dict(kind, text). kind is plain, stutter, repeat, filler or exclamation."""
    toks = text.split()
    out, i = [], 0
    while i < len(toks):
        word = clean(toks[i])
        nxt = clean(toks[i + 1]) if i + 1 < len(toks) else ""
        if word and word == nxt and word in NUMBER_WORDS:  # keep the whole number together, untagged
            j = i + 1
            while j + 1 < len(toks) and clean(toks[j + 1]) == word:
                j += 1
            chunk = " ".join(toks[i:j + 1])
            if out and out[-1]["kind"] == "plain":
                out[-1]["text"] += " " + chunk
            else:
                out.append(dict(kind="plain", text=chunk))
            i = j + 1
        elif word and word == nxt and word not in NATURAL_DOUBLES and word not in EXCLAMATIONS:
            j = i + 1
            while j + 1 < len(toks) and clean(toks[j + 1]) == word:
                j += 1
            out.append(dict(kind="repeat", text=" ".join(toks[i:j + 1])))
            i = j + 1
        elif len(word) >= 2 and nxt.startswith(word) and len(nxt) > len(word) and word not in NOT_FALSE_START:
            out.append(dict(kind="stutter", text=f"{toks[i]} {toks[i + 1]}"))
            i += 2
        elif word in FILLERS or (word == "अ" and not hiacc):  # in HiACC, अ is also the English word "a"
            out.append(dict(kind="filler", text=toks[i]))
            i += 1
        elif word in EXCLAMATIONS or toks[i].endswith("!"):
            out.append(dict(kind="exclamation", text=toks[i]))
            i += 1
        else:
            if out and out[-1]["kind"] == "plain":
                out[-1]["text"] += " " + toks[i]
            else:
                out.append(dict(kind="plain", text=toks[i]))
            i += 1
    return out


def counts(segments):
    c = dict(stutter=0, repeat=0, filler=0, exclamation=0)
    for s in segments:
        if s["kind"] in c:
            c[s["kind"]] += 1
    return c


def to_text(segments):
    return " ".join(s["text"] if s["kind"] == "plain" else f"[{s['kind']}: {s['text']}]" for s in segments)


def internal_pauses(vad, samples, sr, shift_s, min_gap_s=0.3):
    """Pauses inside a chunk, from speech detection, in clip time. Only the time is known, not the position among the words."""
    out = []
    for (_, a_end), (b_start, _) in zip(vad, vad[1:]):
        gap = (b_start - a_end) / sr
        if gap >= min_gap_s:
            out.append(dict(at_s=round(a_end / sr + shift_s, 2), length_s=round(gap, 2)))
    return out


LATIN_OR_DIGIT = re.compile(r"[A-Za-z0-9०-९]")
