# What a translation model is given, and how its answer is finished.
#
# The transcript stays verbatim; only the copy handed to the model is changed, by rules that hold for any Hindi
# sentence (no word lists made for this dataset):
#
# 0. Letter codes. Runs of spoken letter names that are codes ("ज़ेड वी", "एस बी आई") become spaced capitals
#    ("Z V", "S B I"), spaced so that two codes said in a row are not glued into one word.
#
# 1. Digit strings. Runs of four or more spoken digits become a figure (preprocessor.translation.protect_digits).
# 2. Amounts. Spoken numbers of ten or more ("छा सौ", "नवासी हजार", "उन्नीस सौ पचानवे", "डेढ़ लाख") become figures,
#    but only where Hindi number grammar makes them unambiguous: groups in falling order (crore, lakh, thousand,
#    hundred, units), "X सौ" with X of ten or more, a fraction word before a multiplier. Anything else stays words.
#    Number words are a closed set; the tables are the ones the translation checks use (preprocessor.translation).
#    Models copy figures; they mistranslate number words, dialect ones most ("पान सौ" -> "a hundred").
#
# After translation, digit strings come back as spoken digits and amounts as English words in the Indian
# system, written the way the speaker said them ("sixteen hundred", "eighty-nine thousand", "one lakh fifty
# thousand"), so लाख stays lakh.
import re

from preprocessor.text import fold, tokenize
from preprocessor.translation import (DIGIT_OF, HINDI_NUMBER, HINDI_NUMBER_BEFORE_SCALE, HINDI_SCALE, nfold,
                                      protect_digits, restore_digits)

from preprocessor.numbers import ENGLISH_DIGIT_NAMES, LETTER_NAMES       # noqa: E402

# Spoken letter codes ("ज़ेड वी", "वी डब्ल्यू", "एस बी आई"): models garble them ("ZH", "VV"). The 26 letter names are a
# closed set, so a run of them goes to the model as capitals. Several names are everyday Hindi words too (के, जी,
# आई "came", ओ, पी, ए, सी, ई, बी and वी for भी, जे for जो), so a run is only taken as a code when it holds two
# names that are rarely ordinary words, or one such name and a spoken number right after it.
LETTER_OF = {fold(name): letter for letter, name in LETTER_NAMES.items()}
LETTER_OF.update({fold(w): letter for w, letter in (("डब्लू", "W"), ("डबल्यू", "W"), ("डबलू", "W"), ("वाय", "Y"))})
COMMON_WORD_LETTERS = {fold(w) for w in "के जी आई ओ पी ए सी ई बी वी जे".split()}
TRAILING_WORDS = {fold("के"), fold("जी")}                # "ए टी एम के पास" (near the ATM), "पी एम जी": not part of the code

# English number words said in Hindi speech ("वन ट्वेंटी फाइव", "थाउजेंड") are already English: the model writes them
# back as English words, and turning them into figures garbled model names and prices in a blind test
# ("वीवो वी ट्वेंटी सेवन" -> "V twenty"). They are left as they are.
ENGLISH_NUMBER_WORDS = ({fold(w) for w in ENGLISH_DIGIT_NAMES.values()} | {fold(w) for w in (
    "जीरो फौर फाइप फाईब फाइब फाईव सेवेन सेबन सेबेन ऐट टेन इलेवन ट्वेल्व फिफ्टीन ट्वेंटी थर्टी फोर्टी फिफ्टी फर्स्ट फस्ट "
    "सेकंड सेकेंड सेकण्ड थर्ड हंड्रेड थाउजेंड थाउजेन्ड").split()})
DECIMAL_POINT = {fold(w) for w in "पॉइंट प्वाइंट पोइंट दशमलव".split()}
FRACTION_BEFORE_SCALE = {fold("डेढ़"): 1.5, fold("ढाई"): 2.5, fold("अढ़ाई"): 2.5, fold("सवा"): 1.25}
FRACTION_BEFORE_UNIT = {fold("सवा"): 0.25, fold("साढ़े"): 0.5, fold("पौने"): -0.25}
SCALE_AFTER_UNIT = {fold("सो"): 100}                      # "सोला सो"; alone, सो is an ordinary word
UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
         "seventeen eighteen nineteen").split()
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
# a figure the model wrote; not the hour of "11:30", not part of a decimal; an ordinal ending ("12th") is kept apart
FIGURE_RE = re.compile(r"(₹\s?|\bRs\.?\s?|\bINR\s?)?(?<![\d.,:])(\d{1,3}(?:,\d{2,3})+|\d+)(?![.,:]?\d)"
                       r"(st|nd|rd|th)?(/-)?")
ORDINAL = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth",
           "twelve": "twelfth"}
TRAILING_MARKS_RE = re.compile(r"[।॥,?!.;:\"'’”)\]]*$")


def _word(raw):
    pieces = tokenize(raw)
    return nfold(pieces[0]) if len(pieces) == 1 else None


def _unit(word):
    if word in ENGLISH_NUMBER_WORDS:
        return None
    if word in HINDI_NUMBER:
        return HINDI_NUMBER[word]
    if word in DIGIT_OF:
        return int(DIGIT_OF[word])
    return None


# (value, end index exclusive, hundreds style) of the number starting at token i, or None.
def _number_at(words, commas, i):
    n = len(words)

    def scale_at(k, after_unit):
        if k >= n or words[k] is None or words[k] in ENGLISH_NUMBER_WORDS:
            return None
        return HINDI_SCALE.get(words[k]) or (SCALE_AFTER_UNIT.get(words[k]) if after_unit else None)

    if i > 0 and not commas[i - 1] and (words[i - 1] in HINDI_SCALE or words[i - 1] in DECIMAL_POINT
                                        or words[i - 1] in FRACTION_BEFORE_UNIT or words[i - 1] in FRACTION_BEFORE_SCALE):
        return None                                         # "हजार बारा सौ" (a range), "सोला पॉइंट फिफ्टी", "साढ़े ग्यारह बजे"
    total, last_scale, j, hundreds_style = 0, float("inf"), i, False
    while j < n and words[j] is not None:
        w, nxt = words[j], (words[j + 1] if j + 1 < n else None)
        group, used = None, 0
        if w in FRACTION_BEFORE_SCALE and scale_at(j + 1, False):
            group, used = FRACTION_BEFORE_SCALE[w], 1
        elif w in FRACTION_BEFORE_UNIT and _unit(nxt) is not None and scale_at(j + 2, True):
            group, used = _unit(nxt) + FRACTION_BEFORE_UNIT[w], 2
        elif _unit(w) is not None:
            group, used = _unit(w), 1
        elif w in HINDI_NUMBER_BEFORE_SCALE and scale_at(j + 1, False):
            group, used = HINDI_NUMBER_BEFORE_SCALE[w], 1
        if group is None or (j > i and commas[j - 1]):     # a comma ends a number, as in the English
            break
        scale = scale_at(j + used, True)
        if scale is None:                                   # units end the number
            total += group
            j += used
            break
        if scale >= last_scale:
            break                                           # "बारह सौ पंद्रह सौ": a new number starts here
        if scale == 100 and group >= 10 and total == 0:     # "सोला सौ", "उन्नीस सौ पचानवे"
            hundreds_style = True
        total += group * scale
        last_scale = scale
        j += used + 1
        if commas[j - 1]:
            break
    if j == i or total != int(total):
        return None
    if j < n and words[j] in DECIMAL_POINT:
        return None                                         # the whole part of a decimal: left as words
    total = int(total)
    if total < 10 and last_scale == float("inf"):
        return None                                         # एक, दो, ... alone are too often ordinary words
    return total, j, hundreds_style


# Spoken amounts of ten or more -> figures. Returns (text, [(value, hundreds style)]).
def protect_numbers(sentence):
    tokens = sentence.split()
    words = [_word(t) for t in tokens]
    commas = [t.endswith(",") for t in tokens]
    out, found, i = [], [], 0
    while i < len(tokens):
        hit = _number_at(words, commas, i)
        if hit is None:
            out.append(tokens[i])
            i += 1
            continue
        value, end, style = hit
        out.append(f"{value}{TRAILING_MARKS_RE.search(tokens[end - 1]).group(0)}")
        found.append((value, style))
        i = end
    return " ".join(out), found


def _words_99(n):
    if n < 20:
        return UNITS[n]
    return TENS[n // 10 - 2] + ("-" + UNITS[n % 10] if n % 10 else "")


# English words in the Indian system: 150000 -> "one lakh fifty thousand"; 1600 said as सोला सौ ->
# "sixteen hundred".
def number_words(n, hundreds_style=False):
    if hundreds_style and 1000 <= n < 10000:
        head, rest = divmod(n, 100)
        return f"{_words_99(head)} hundred" + (f" {_words_99(rest)}" if rest else "")
    parts = []
    crore, n = divmod(n, 10 ** 7)
    lakh, n = divmod(n, 10 ** 5)
    thousand, n = divmod(n, 1000)
    hundred, rest = divmod(n, 100)
    if crore:
        parts.append(f"{number_words(crore)} crore")
    if lakh:
        parts.append(f"{_words_99(lakh)} lakh")
    if thousand:
        parts.append(f"{_words_99(thousand)} thousand")
    if hundred:
        parts.append(f"{UNITS[hundred]} hundred")
    if rest or not parts:
        parts.append(_words_99(rest))
    return " ".join(parts)


# 12 -> "twelfth", 27 -> "twenty-seventh", 20 -> "twentieth".
def ordinal_words(n):
    words = number_words(n)
    head, _, last = words.rpartition(" ")
    stem, dash, unit = last.rpartition("-")
    if unit in ORDINAL:
        unit = ORDINAL[unit]
    elif unit.endswith("y"):
        unit = unit[:-1] + "ieth"
    else:
        unit += "th"
    return (head + " " if head else "") + stem + dash + unit


# Each protected amount found as a figure in the English becomes words. Returns (text, [values not found]).
def restore_numbers(english, numbers):
    missing = []
    for value, style in numbers:
        for m in FIGURE_RE.finditer(english):
            if int(m.group(2).replace(",", "")) != value:
                continue
            words = ordinal_words(value) if m.group(3) else number_words(value, style)
            before, after = english[:m.start()], english[m.end():]
            if after.startswith("%"):
                words, after = words + " percent", after[1:]
            if m.group(1) and not re.match(r"\s*(rupee|rs\b)", after, re.I):
                words += " rupees"
            if before and before[-1].isalnum():
                before += " "
            if after and after[0].isalnum():
                after = " " + after
            english = before + words + after
            break
        else:
            missing.append(value)
    return english, missing


# True for a token that says a digit or a number, or is a figure.
def _number_word(raw):
    word = _word(raw)
    return bool(re.match(r"\d", raw)) or (word is not None and (word in DIGIT_OF or word in HINDI_NUMBER))


# Runs of spoken letter names that are codes -> capitals ("ज़ेड वी," -> "Z V,"). Returns (text, [codes]).
def protect_letters(sentence):
    tokens = sentence.split()
    words = [_word(t) for t in tokens]
    out, codes, i = [], [], 0
    while i < len(tokens):
        j = i
        while j < len(tokens) and words[j] in LETTER_OF:
            j += 1
            if tokens[j - 1].endswith(","):
                break                                       # "ज़ेड वी, छह": the comma ends the code
        while j - i > 2 and words[j - 1] in TRAILING_WORDS and not tokens[j - 1].endswith(","):
            j -= 1
        clear = sum(1 for w in words[i:j] if w not in COMMON_WORD_LETTERS)
        number_after = j < len(tokens) and _number_word(tokens[j])
        if j - i >= 2 and (clear >= 2 or (clear >= 1 and number_after)):
            code = " ".join(LETTER_OF[w] for w in words[i:j])    # spaced: "U P I I D" can still be read as UPI ID
            out.append(code + TRAILING_MARKS_RE.search(tokens[j - 1]).group(0))
            codes.append(code)
            i = j
        else:
            out.append(tokens[i])
            i += 1
    return " ".join(out), codes


# The model's copy of one Hindi sentence. Returns (text, protection) for finish().
def prepare(sentence):
    text, codes = protect_letters(sentence)
    text, figures = protect_digits(text)
    text, numbers = protect_numbers(text)
    return text, {"digits": figures, "numbers": numbers, "codes": codes}


# Digit strings the model wrote as one figure ("4281, 18308" -> "428118308"): found as the joined figure and
# written back as the spoken groups, "four two eight one, one eight three zero eight".
def _restore_joined(english, missing):
    from preprocessor.translation import ENGLISH_DIGIT_WORDS
    spoken = lambda figure: " ".join(ENGLISH_DIGIT_WORDS[int(d)] for d in figure)        # noqa: E731
    i = 0
    while i < len(missing):
        for j in range(len(missing), i + 1, -1):                # the longest run of neighbours first
            joined = "".join(missing[i:j])
            m = re.search(r"(?<!\d)" + r"[,\s-]?".join(joined) + r"(?!\d)", english)
            if m:
                before, after = english[:m.start()], english[m.end():]
                english = (before + (" " if before and before[-1].isalnum() else "")
                           + ", ".join(spoken(f) for f in missing[i:j])
                           + (" " if after and after[0].isalnum() else "") + after)
                i = j
                break
        else:
            i += 1
    return english


# Digit strings back as spoken digits, amounts back as words.
def finish(english, protection):
    english, missing = restore_digits(" ".join(english.split()), protection["digits"])
    if len(missing) > 1:
        english = _restore_joined(english, missing)
    return restore_numbers(english, protection["numbers"])[0]
