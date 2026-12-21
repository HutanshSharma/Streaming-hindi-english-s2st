# Figures and ID codes -> the words a speaker says.
#
# hi_text may not contain digits or Latin letters, but scripts often write
# numbers as figures ("ZW, 4281, 18308"). They are read letter by letter and digit
# by digit, normally with English names ("ज़ेड डब्ल्यू, फ़ोर टू एट वन"), but some
# speakers use Hindi digit names ("चार दो आठ एक"). Both readings can be rendered;
# wordalignment.digit_reading decides which one the audio supports.
import re

from preprocessor.text import tokenize

# The spellings the scripts already use for these words.
ENGLISH_DIGIT_NAMES = {"0": "ज़ीरो", "1": "वन", "2": "टू", "3": "थ्री", "4": "फ़ोर",
                       "5": "फ़ाइव", "6": "सिक्स", "7": "सेवन", "8": "एट", "9": "नाइन"}
HINDI_DIGIT_NAMES = {"0": "शून्य", "1": "एक", "2": "दो", "3": "तीन", "4": "चार",
                     "5": "पाँच", "6": "छह", "7": "सात", "8": "आठ", "9": "नौ"}
LETTER_NAMES = {"A": "ए", "B": "बी", "C": "सी", "D": "डी", "E": "ई", "F": "एफ़", "G": "जी",
                "H": "एच", "I": "आई", "J": "जे", "K": "के", "L": "एल", "M": "एम", "N": "एन",
                "O": "ओ", "P": "पी", "Q": "क्यू", "R": "आर", "S": "एस", "T": "टी", "U": "यू",
                "V": "वी", "W": "डब्ल्यू", "X": "एक्स", "Y": "वाई", "Z": "ज़ेड"}
ENGLISH_DIGIT_WORDS = {"zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"}

# Words a speaker uses to say a number, for the reviewers' number list (generator/review.py).
# Hindi 0-100 and multipliers, English number names as the scripts write them, and the
# spoken variants of six. Compared after preprocessor.text.fold (nukta and chandrabindu ignored).
HINDI_NUMBER_WORDS = (
    "शून्य एक दो तीन चार पाँच छह छः छे सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह पन्द्रह सोलह सत्रह अठारह "
    "उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस अठाईस उनतीस तीस इकतीस बत्तीस "
    "तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस "
    "छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी "
    "अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे "
    "सौ हज़ार हजार लाख करोड़ अरब डेढ़ ढाई सवा साढ़े पौने"
).split()
ENGLISH_NUMBER_WORDS = list(ENGLISH_DIGIT_NAMES.values()) + (
    "टेन इलेवन ट्वेल्व हंड्रेड थाउज़ेंड डबल ट्रिपल").split()
# On their own these are usually ordinary words ("a", "give", "forest"), not numbers.
AMBIGUOUS_NUMBER_WORDS = ("एक", "दो", "वन", "सवा", "पौने")

DEVANAGARI_TO_ASCII_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
FIGURE_RE = re.compile(r"[0-9A-Za-z]+")
# Figures glued to other text or joined by '.', ':', '/', '%' or '-' have no single
# spoken form ("4.5", "7:30", "5रुपये"). Such lines must be rewritten by hand.
AMBIGUOUS_FIGURE_RE = re.compile(r"[0-9A-Za-z][.:/%\-][0-9A-Za-z]|[0-9A-Za-z][.:/%]|"
                                 r"(?<=[ऀ-ॿ])[0-9A-Za-z]|[0-9A-Za-z](?=[ऀ-ॿ])")


# The figure / ID-code runs of a line as (start, end, text).
#
# Raises ValueError when a figure has no single spoken form.
def figure_runs(line):
    line = line.translate(DEVANAGARI_TO_ASCII_DIGITS)
    ambiguous = AMBIGUOUS_FIGURE_RE.search(line)
    if ambiguous:
        raise ValueError(f"unsupported figure format {ambiguous.group(0)!r} in: {line}")
    return [(m.start(), m.end(), m.group(0)) for m in FIGURE_RE.finditer(line)]


# 'ZW4281' -> 'ज़ेड डब्ल्यू फ़ोर टू एट वन'. reading picks English ("en") or Hindi
# ("hi") digit names; letters always use their English names.
def spoken_form(figure, reading="en"):
    digits = HINDI_DIGIT_NAMES if reading == "hi" else ENGLISH_DIGIT_NAMES
    return " ".join(digits[c] if c.isdigit() else LETTER_NAMES[c.upper()] for c in figure)


# Replace every figure run by its spoken form. readings: one "en"/"hi" per run
# (default all "en"). Returns (text, changed).
def spell_out(line, readings=None):
    line = line.translate(DEVANAGARI_TO_ASCII_DIGITS)
    runs = figure_runs(line)
    readings = readings or ["en"] * len(runs)
    pieces, position = [], 0
    for (start, end, figure), reading in zip(runs, readings):
        pieces += [line[position:start], spoken_form(figure, reading)]
        position = end
    pieces.append(line[position:])
    return "".join(pieces), bool(runs)


# (first word index, word count) of figure run `run_index` in tokenize(spell_out(line)).
def run_word_span(line, run_index, readings=None):
    line = line.translate(DEVANAGARI_TO_ASCII_DIGITS)
    runs = figure_runs(line)
    readings = readings or ["en"] * len(runs)
    start, _, figure = runs[run_index]
    prefix, _ = spell_out(line[:start], readings[:run_index])
    return len(tokenize(prefix)), len(figure)


# Digits the Hindi line asks the speaker to read (written-out English digit names
# plus every digit of a figure) vs the English digit words of the Hinglish line,
# which is how the speaker was told to read them. Returns (n_hindi, n_hinglish).
def digit_count_check(hindi_line, hinglish_line):
    line = hindi_line.translate(DEVANAGARI_TO_ASCII_DIGITS)
    in_figures = sum(1 for _, _, figure in figure_runs(line) for c in figure if c.isdigit())
    written_out = sum(1 for w in tokenize(line) if w in ENGLISH_DIGIT_NAMES.values())
    in_hinglish = sum(1 for w in tokenize(hinglish_line.lower()) if w in ENGLISH_DIGIT_WORDS)
    return in_figures + written_out, in_hinglish
