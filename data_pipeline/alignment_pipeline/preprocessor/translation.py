# What every machine translation needs, whichever model made it: digit-string protection
# and the checks on the result. Also the IndicTrans2 translator (one sentence at a time).
#
# The default translator is Sarvam-Translate (preprocessor.sarvam_translate); it uses the
# protection and the checks of this module. The IndicTrans2 model here is AI4Bharat IndicTrans2
# indic-en 1B (MIT), run as its model card says: the IndicTransToolkit processor normalises the
# sentence and adds the language tags, beam search with 5 beams, at most 256 tokens in and out.
#
# Trying the models on real clips showed where they go wrong, so these guards sit around them:
#
# - Numbers. A translation can read well and still drop "पचहत्तर हज़ार" or turn "पान सौ" into
#   "a hundred". `number_issues` parses the numbers of ten and above in the Hindi sentence and
#   looks for each among the numbers of the English.
# - Lakh and crore. Amounts stay in the Indian system: where the Hindi says लाख or करोड़, the
#   English must say "lakh" or "crore", not "million", "hundred thousand" or figures alone.
#
# - Digit strings. In a phone number of eleven spoken digits it dropped one. A run of four or
#   more spoken digits ("आठ शून्य छे एक …") is therefore replaced by its figure ("8061…")
#   before translation; the toolkit protects figures of four or more digits with a
#   placeholder, so the model copies them. Afterwards the figure is written back as spoken
#   digits ("eight zero six one …"), which is how a person, and a TTS voice, reads an ID.
# - Romanised Hindi. Long rambling sentences can come out as "Aaya toh ghar se thoda …"
#   instead of English. `issues` detects that; the driver then splits the sentence further.
# - Another script left in the English. Sarvam-Translate is a language model with one vocabulary
#   for every script, and a word it does not know it may copy or half-transliterate ("Khसरा",
#   "Amazon লেনদেন"), sometimes with glossed alternatives ("गड़बड़ (corruption/irregularity)").
#   `foreign_letters` finds such letters; `check_english` adds them to the checks of `issues`.
#   prepare_text gives those lines to IndicTrans2, whose output vocabulary is built for English.
# - Spoken fractions. सवा / साढ़े / पौने before a number and डेढ़ / ढाई alone are a clock time or a fraction
#   (सवा दस 10:15, साढ़े दस 10:30, पौने नौ 8:45, डेढ़ 1½). Sarvam-Translate sometimes shifts them ("9:45" for पौने नौ).
#   `fraction_issues` checks that the English says the value in any usual form; those lines go to IndicTrans2 too.
# - Every sentence is checked after translation (`issues`): digits kept, in English, not
#   empty, plausible length. What still fails is listed for a person, and its clip is held
#   back by the pipeline until someone has looked.
import re
import unicodedata

import torch

from preprocessor.numbers import ENGLISH_DIGIT_NAMES, HINDI_DIGIT_NAMES
from preprocessor.text import fold, tokenize

REPO = "ai4bharat/indictrans2-indic-en-1B"
REVISION = "ac3daf0ecd37be3b6957764a9179ab2b07fa9d6a"
MIN_DIGIT_RUN = 4                     # the toolkit only protects figures of four or more digits

DIGIT_OF = {fold(name): digit for table in (ENGLISH_DIGIT_NAMES, HINDI_DIGIT_NAMES) for digit, name in table.items()}
# Other spellings of the digit names. Verbatim transcripts write what the speaker said: a survey of the
# 100 h build found about 1,000 digit words inside digit strings written in one of these ways
# ("सून्य" 169 times, "छै" 110, "छ" 94). A digit word the table does not know cuts the string in two,
# and the pieces that are too short to protect are where a model drops digits.
DIGIT_VARIANTS = {
    "0": "जीरो सून्य सुन्य शुन्य सून्न सुन्न शून्न शुन्न शून्ना शून",
    "2": "दौ दू दु दुई दोई",
    "3": "तिन थिरी थिरि",
    "4": "च्यार चाँर फौर",
    "5": "पाच पाँन फाइप फाईब फाइब फाईव",
    "6": "छः छे छै छ छेह छौ छए छैय छोह",
    "7": "सेवेन सेबन सेबेन शात साँत",
    "8": "ऐट आट आँठ आथ",
    "9": "नौं नऊ नओ नाओ",
}
DIGIT_OF.update({fold(word): digit for digit, words in DIGIT_VARIANTS.items() for word in words.split()})
# Words that name a digit only inside a digit string and are ordinary words elsewhere ("नो" no,
# "पान" betel leaf, "फॉर" for). They count when the string also has three digit words from DIGIT_OF.
LOOSE_DIGIT_OF = {fold(word): digit for digit, words in {
    "0": "सून सुन", "4": "फॉर", "5": "पान", "6": "छा छो", "9": "नो नव"}.items() for word in words.split()}
REPEATS = {fold("डबल"): 2, fold("ट्रिपल"): 3, fold("त्रिपल"): 3}      # "डबल जीरो" is said for 00
AT_WORDS = {fold("एट"), fold("ऐट")}                   # "एट द रेट", "ऐट ओके": "@" after an id, not an eight
# what follows such an "@": "द रेट", or the letters of a mail domain. Any other word after एट leaves it an eight
# ("थ्री ज़ीरो एट पर" is ...308 on ...).
AT_NEXT = {fold(w) for w in "द दी रेट ओके जी जीमेल याहू".split()}
SURE_DIGITS_FOR_LOOSE = 3
MULTIPLIERS = {fold(w) for w in "सौ हजार हज़ार लाख करोड़ अरब".split()}
ENGLISH_DIGIT_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
DIGIT_OF_ENGLISH = {w: str(i) for i, w in enumerate(ENGLISH_DIGIT_WORDS)} | {"oh": "0"}
# Romanised Hindi words that are not English words. Two or more of them in an "English"
# sentence mean the model transliterated instead of translating.
ROMAN_HINDI = frozenset(
    "toh hai hain mein nahi nahin aap matlab kya tha thi raha rahe rahi aur yeh woh bhi ko ki ka ke kar liye hoga "
    "karna hua kuch bahut abhi yahan wahan aaya aaye ghar thoda se ek jo ne ye wo kaise kyun kahan phir lekin mera "
    "meri tum uska unka inka koi gaya gayi kiya diya liya bola bole jaana jana aana hota hoti wala wali humko "
    "aapko usko isko kahin itna utna jaise aise waise".split())


_TWO_PIECE_VOWELS = {chr(0x93E) + chr(0x947): chr(0x94B), chr(0x93E) + chr(0x948): chr(0x94C)}      # ा+े -> ो, ा+ै -> ौ


# fold(), plus the vowel signs some transcripts type as two pieces ("काेर्ट" for "कोर्ट").
def nfold(text):
    text = fold(text)
    for pieces, sign in _TWO_PIECE_VOWELS.items():
        text = text.replace(pieces, sign)
    return text


# ("sure" | "loose" | "repeat", value) for a token that can stand in a spoken digit string, else None.
def _kind(raw_token):
    pieces = tokenize(raw_token)
    if len(pieces) != 1:
        return None
    word = nfold(pieces[0])
    if word in DIGIT_OF:
        return "sure", DIGIT_OF[word]
    if word in LOOSE_DIGIT_OF:
        return "loose", LOOSE_DIGIT_OF[word]
    if word in REPEATS:
        return "repeat", REPEATS[word]
    return None


# The digit a raw token names ("नौ," -> "9"), or None.
def _digit(raw_token):
    kind = _kind(raw_token)
    return kind[1] if kind and kind[0] == "sure" else None


# [(first token, last token, digits)] for runs of spoken digits in a Hindi sentence.
#
# - A digit word followed by a multiplier ("दो हजार") is a number, not part of a digit string.
# - "डबल" / "ट्रिपल" before a digit word repeat that digit ("डबल जीरो" -> 00).
# - A loose digit word ("नो", "पान") counts only in a stretch with SURE_DIGITS_FOR_LOOSE sure ones.
def digit_runs(sentence, min_run=1):
    tokens = sentence.split()
    kinds = [_kind(t) for t in tokens]
    for j in range(1, len(tokens) - 1):                    # a digit string, then "एट", then letters: the "@" of an id
        following = tokenize(tokens[j + 1])
        if (kinds[j] and kinds[j - 1] and kinds[j - 1][0] == "sure" and not kinds[j + 1]
                and nfold(tokenize(tokens[j])[0]) in AT_WORDS and following and nfold(following[0]) in AT_NEXT):
            kinds[j] = None

    def before_multiplier(j):
        following = tokenize(tokens[j + 1]) if j + 1 < len(tokens) else []
        return bool(following) and fold(following[0]) in MULTIPLIERS

    runs, i = [], 0
    while i < len(tokens):
        j, parts = i, []                                   # parts: (first token, last token, kind, digits)
        while j < len(tokens) and kinds[j]:
            kind, value = kinds[j]
            if kind == "repeat":
                nxt = kinds[j + 1] if j + 1 < len(tokens) else None
                if not nxt or nxt[0] == "repeat" or before_multiplier(j + 1):
                    break
                parts.append((j, j + 1, nxt[0], nxt[1] * value))
                j += 2
            elif before_multiplier(j):
                break
            else:
                parts.append((j, j, kind, value))
                j += 1
        if sum(1 for p in parts if p[2] == "sure") >= SURE_DIGITS_FOR_LOOSE:
            stretches = [parts]
        else:                                              # too few sure digits: the loose words are ordinary words
            stretches, current = [], []
            for part in parts:
                if part[2] == "sure":
                    current.append(part)
                elif current:
                    stretches.append(current)
                    current = []
            if current:
                stretches.append(current)
        for stretch in stretches:
            digits = "".join(p[3] for p in stretch)
            if len(digits) >= min_run:
                runs.append((stretch[0][0], stretch[-1][1], digits))
        i = max(j, i + 1)
    return runs


# Replace runs of MIN_DIGIT_RUN or more spoken digits by their figure. Returns (text, [figures]).
def protect_digits(sentence):
    tokens, figures = sentence.split(), []
    for first, last, digits in reversed(digit_runs(sentence, MIN_DIGIT_RUN)):
        trailing = re.search(r"[।॥,?!.;:\"'’”)\]]*$", tokens[last]).group(0)       # punctuation after the last digit word
        tokens[first:last + 1] = [digits + trailing]
        figures.append(digits)
    return " ".join(tokens), figures[::-1]


# Write each protected figure back as spoken digits. Returns (text, [figures not found]).
# A model may group a figure ("98765 43210", "987-654-3210") or glue it to a code ("APL2023");
# both are found, and the spoken digits are set off by spaces.
def restore_digits(english, figures):
    missing = []
    for figure in figures:
        spoken = " ".join(ENGLISH_DIGIT_WORDS[int(d)] for d in figure)
        match = re.search(r"(?<!\d)" + r"[,\s-]?".join(figure) + r"(?!\d)", english)
        if not match:
            missing.append(figure)
            continue
        before, after = english[:match.start()], english[match.end():]
        if before and before[-1].isalnum():
            before += " "
        if after and after[0].isalnum():
            after = " " + after
        english = before + spoken + after
    return english, missing


# Digits of the digit strings in an English sentence, in order: runs of digit words or figures.
def english_digit_strings(english, min_len=3):
    digits, run, repeat = [], "", 1
    for token in re.findall(r"[a-z]+|\d+|[^\sa-z\d]", english.lower()):
        if token in ("double", "triple"):
            repeat = 2 if token == "double" else 3             # "double zero", "triple nine"
            continue
        if token in DIGIT_OF_ENGLISH:
            run += DIGIT_OF_ENGLISH[token] * repeat
        elif token.isdigit():
            run += token
        elif token in (",", "-"):
            continue
        else:
            if len(run) >= min_len:
                digits.append(run)
            run = ""
        repeat = 1
    if len(run) >= min_len:
        digits.append(run)
    return digits


# --- numbers ---------------------------------------------------------------------------------
# Hindi number words 0-99 with the spellings met in the transcripts; the position is the value.
_HINDI_0_99 = (
    "शून्य एक दो तीन चार पाँच छह सात आठ नौ "
    "दस ग्यारह/ग्यारा बारह/बारा तेरह चौदह/चौदा पंद्रह/पन्द्रह/पंद्रा/पन्द्रा सोलह/सोला सत्रह/सतरह/सत्रा अठारह/अट्ठारह/अठारा उन्नीस/उन्निस "
    "बीस इक्कीस/इक्किस/ईक्कीस बाईस/बाइस तेईस/तेइस चौबीस पच्चीस/पचीस छब्बीस सत्ताईस/सत्ताइस अट्ठाईस/अठाईस/अट्ठाइस उनतीस/उन्तीस "
    "तीस इकतीस/इकत्तीस बत्तीस तैंतीस/तेंतीस चौंतीस/चौतीस पैंतीस/पेंतीस छत्तीस सैंतीस/सेंतीस अड़तीस उनतालीस/उन्तालीस "
    "चालीस इकतालीस/एकतालीस बयालीस/ब्यालीस तैंतालीस/तेंतालीस चवालीस/चौवालीस पैंतालीस/पेंतालीस छियालीस सैंतालीस/सेंतालीस अड़तालीस उनचास/उन्चास "
    "पचास इक्यावन/इक्कावन बावन तिरपन/तिरेपन चौवन/चौव्वन पचपन छप्पन सत्तावन अट्ठावन/अठावन उनसठ "
    "साठ इकसठ बासठ तिरसठ/तिरेसठ चौंसठ/चौसठ पैंसठ/पेंसठ छियासठ सड़सठ/सरसठ अड़सठ उनहत्तर/उन्हत्तर "
    "सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी/उनासी "
    "अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी/अठासी नवासी "
    "नब्बे इक्यानवे/इक्यानबे बानवे/बानबे तिरानवे/तिरानबे चौरानवे/चौरानबे पचानवे/पंचानवे/पचानबे छियानवे/छियानबे सत्तानवे/सत्तानबे "
    "अट्ठानवे/अठानवे/अट्ठानबे निन्यानवे/निन्यानबे"
).split()
assert len(_HINDI_0_99) == 100
HINDI_NUMBER = {fold(word): value for value, entry in enumerate(_HINDI_0_99) for word in entry.split("/")}
HINDI_NUMBER.update({fold(word): value for word, value in (("टेन", 10), ("ट्वेंटी", 20), ("थर्टी", 30), ("फोर्टी", 40), ("फिफ्टी", 50))})
# Spoken and dialect forms found in the 100 h build ("गुन्नीस सौ सत्तानवे"), most of them in the clips that read
# numbers aloud. One entry per value: a duplicate key in a dict literal would silently drop the earlier spellings.
_MORE_SPELLINGS = {
    1: "फर्स्ट फस्ट", 2: "दुइ सेकंड सेकेंड सेकण्ड", 3: "थर्ड तीन्ही", 5: "पाँस",
    11: "इग्यारह यारह एग्यारह ग्याराह", 12: "ट्वेल्व बारः", 13: "तेरेह", 14: "चउदा चौदः", 15: "पन्द्र पंद्र पंदरा पन्द्राह फिफ्टीन पंद्रेह पंधरा",
    16: "सोलाह", 17: "सत्राह", 18: "अट्ठारा अठरह अठ्ठारह", 19: "गुन्नीस उनीस उन्नैस उनईस ओन्नइस उनैस उनिस उनइस",
    20: "बीसो", 21: "एक्कैस एकइस इक्तईस", 22: "बावीस", 23: "तैस तेवीस तैवीस", 24: "चौवीस चौबिस", 25: "पच्चिस", 26: "छबीस",
    27: "सताईस", 28: "अठ्ठाइस", 31: "एकत्रिस", 33: "तैतीस", 35: "पैतीस पैंतिस", 38: "अडतिस", 39: "उनचालीस",
    40: "चालिस", 42: "बियालीस", 43: "तैंतालिस तिरतालीस", 45: "पैंतालिस", 50: "पच्चास", 51: "इकावन", 52: "वावन", 53: "त्रेपन",
    54: "चव्वन", 59: "उनसाठ", 65: "पैसठ", 67: "सतसठ", 69: "उनसत्तर", 72: "बेहेत्तर", 75: "पछत्तर पचहतर", 77: "सतत्तर",
    78: "अठहतर", 83: "तिरयासी", 84: "चोरयासी", 85: "पच्चासी", 88: "एट्ठासी", 90: "नब्भे नभ्भे",
    94: "चौरयानवे चौरानमे चोरानवे", 98: "अंठानवे", 99: "निनानवे नन्यानवे", 500: "पानसौ"}
HINDI_NUMBER.update({fold(word): value for value, words in _MORE_SPELLINGS.items() for word in words.split()})
LOAN_TENS = {fold(word) for word in "ट्वेंटी थर्टी फोर्टी फिफ्टी".split()}
# Number words only when a multiplier follows; elsewhere ordinary words ("तेरा" your, "पान" betel leaf).
HINDI_NUMBER_BEFORE_SCALE = ({fold(word): value for word, value in (("तेरा", 13), ("एको", 1), ("चाल", 4), ("चे", 6), ("सत्र", 17),
                                                                   ("बैस", 22), ("सतर", 70))}
                             | {word: int(digit) for word, digit in LOOSE_DIGIT_OF.items()})
HINDI_SCALE = {fold(word): value for word, value in (
    ("सौ", 100), ("सै", 100), ("शौ", 100), ("हंड्रेड", 100), ("हजार", 1000), ("हज्जार", 1000), ("हज़अर", 1000),
    ("थाउजेंड", 1000), ("थाउजेन्ड", 1000), ("लाख", 100000), ("लाक", 100000), ("लैक्स", 100000), ("करोड़", 10000000))}
HINDI_SCALE_AFTER_NUMBER = {fold("सो"): 100}      # "उन्नीस सो" is nineteen hundred; "सो" on its own is an ordinary word
HINDI_NOT_A_STUTTER = {fold("कर")}                # starts like करोड़ but is the verb ("दस कर दो")
HINDI_FRACTION = {fold(word) for word in "डेढ़ ढाई अढ़ाई सवा साढ़े पौने".split()}      # "साढ़े छह बजे": no single value to compare
MIN_CHECKED_NUMBER = 10               # below ten a number word is too often an ordinary word ("एक", "दो")

ENGLISH_UNITS = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
                 "seventeen eighteen nineteen").split()
ENGLISH_TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()
ENGLISH_VALUE = {w: i for i, w in enumerate(ENGLISH_UNITS)} | {w: 20 + 10 * i for i, w in enumerate(ENGLISH_TENS)}
ENGLISH_VALUE.update({w: i for i, w in enumerate(
    "zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth "
    "fifteenth sixteenth seventeenth eighteenth nineteenth".split())})
ENGLISH_VALUE.update({w: 20 + 10 * i for i, w in enumerate(
    "twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth".split())})
del ENGLISH_VALUE["zeroth"], ENGLISH_VALUE["second"]          # "a second", "second" as a time unit
ENGLISH_ORDINAL = {w for w in ENGLISH_VALUE if w.endswith(("th", "st", "rd"))}
ENGLISH_SCALE = {"hundred": 100, "thousand": 1000, "lakh": 100000, "lakhs": 100000, "lac": 100000, "lacs": 100000,
                 "crore": 10000000, "crores": 10000000, "million": 1000000, "billion": 1000000000}


# [(value, bare)] for the numbers said in a Hindi sentence that a translation has to keep: amounts, years
# and counts of ten or more ("पाँच हज़ार दो सौ" -> 5200). Numbers below ten, a number after a fraction word and
# spoken digit strings are left out (`issues` compares digit strings digit for digit). bare: the number is a multiplier with no number word before it
# ("तैंतालिस हज़ार" with a spelling the table does not know, or "को सौ का नोट"), so only its size is sure.
def _hindi_number_items(sentence):
    values = []
    state = {"total": 0, "group": 0, "last": None, "skip": False, "scale": None, "bare": False, "tokens": 0}
    pending_skip = False

    def close():
        value = state["total"] + state["group"]
        if state["last"] is not None and not state["skip"] and value >= MIN_CHECKED_NUMBER:
            values.append((value, state["bare"] and state["tokens"] == 1))
        state.update(total=0, group=0, last=None, skip=False, scale=None, bare=False, tokens=0)

    words, cut_off, comma_after = [], [], []
    for raw in sentence.split():
        pieces = tokenize(raw)
        parts = nfold(pieces[0]).split() if len(pieces) == 1 else []     # fold turns a hyphen into a space
        words.append(parts[-1] if parts else None)                      # "अड़ता-अड़तालीस": the word said in full
        cut_off.append(len(parts) != 1)
        comma_after.append(raw.endswith(","))
    for i, word in enumerate(words):
        number = HINDI_NUMBER.get(word)
        if number is None and word in DIGIT_OF:
            number = int(DIGIT_OF[word])
        scale = HINDI_SCALE.get(word)
        if scale is None and number is None and state["last"] == "number":
            scale = HINDI_SCALE_AFTER_NUMBER.get(word)
        before_scale_only = False
        if number is None and scale is None and i + 1 < len(words) and words[i + 1] in HINDI_SCALE:
            number = HINDI_NUMBER_BEFORE_SCALE.get(word)
            before_scale_only = number is not None
        if number is None and scale is None:
            if (state["last"] == "number" and word and len(word) >= 2 and word not in HINDI_NOT_A_STUTTER
                    and any(s != word and s.startswith(word) for s in HINDI_SCALE)):
                state["skip"] = True                        # "बारा हज बारा हजार": a broken-off multiplier, the number is said again
            close()
            pending_skip = word in HINDI_FRACTION
            continue
        if state["last"] is None:
            # A multiplier with nothing before it is "a hundred"; after a broken-off word ("पैं-सठ हज़ार") it is
            # the rest of a number that cannot be read, so it is not compared.
            broken = scale is not None and i > 0 and cut_off[i - 1]
            state["skip"], pending_skip = pending_skip or broken, False
            state["bare"] = scale is not None
        state["tokens"] += 1
        if number is not None:
            loan_unit = state["last"] == "number" and number < 10 and i > 0 and words[i - 1] in LOAN_TENS
            if state["last"] == "number" and not loan_unit:      # "पच्चीस तीस", "दो हजार इक्कीस दो हजार बाईस": a new number
                close()
                state["tokens"] = 1
            elif state["last"] == "hundred" and (state["bare"] or state["skip"] or before_scale_only):
                close()                                         # "सौ दो सौ", "ढाई सौ तीन सौ", "चार सौ पान सौ": a new number
                state["tokens"] = 1
            state["group"] += number
            state["last"] = "number"
        elif scale == 100:
            if state["group"] >= 100:
                close()
            state["group"] = max(state["group"], 1) * 100
            state["last"] = "hundred"
        else:
            if state["scale"] is not None and scale >= state["scale"]:        # "एक लाख ... दो लाख": a new number
                carried = state["group"]
                state["group"] = 0
                close()
                state["group"] = carried
            state["total"] += max(state["group"], 1) * scale
            state["group"], state["last"], state["scale"] = 0, "scale", scale
        if comma_after[i] and not (state["last"] == "scale" and state["scale"] >= 1000 and i + 1 < len(words)
                                   and (words[i + 1] in HINDI_NUMBER or words[i + 1] in DIGIT_OF
                                        or words[i + 1] in HINDI_NUMBER_BEFORE_SCALE)
                                   and any(w in HINDI_SCALE for w in words[i + 2:i + 5])):
            close()                                         # "सात सौ इक्यावन, तीन सौ दो": a comma ends a number, as in the English
    close()
    return values


# Values of the numbers in an English sentence, written as figures or words; ordinals count
# ("17th", "seventeenth"), a figure before a scale word is multiplied ("10 lakh"), and a year
# said in two halves is read as one ("nineteen ninety-four"). Strings of single digit words
# are left out.
def english_numbers(english, years=True):
    tokens = re.findall(r"\d[\d,]*(?:\.\d+)?|[a-z]+|[^\sa-z\d]", english.lower().replace("-", " "))
    values, i = [], 0
    while i < len(tokens):
        token = tokens[i]
        if token[0].isdigit():
            text = token.replace(",", "").rstrip(".")
            value = float(text) if "." in text else int(text)
            if i + 1 < len(tokens) and tokens[i + 1] in ENGLISH_SCALE:
                value = value * ENGLISH_SCALE[tokens[i + 1]]
                value = int(value) if value == int(value) else value
                i += 1
            values.append(value)
            i += 1
            continue
        if token in ("a", "an") and i + 1 < len(tokens) and tokens[i + 1] in ENGLISH_SCALE:
            i += 1                                          # "a hundred", "a lakh"
            token = tokens[i]
        if token not in ENGLISH_VALUE and token not in ENGLISH_SCALE:
            i += 1
            continue
        j, words = i, []
        while j < len(tokens):
            following = tokens[j + 1] if j + 1 < len(tokens) else ""
            if words and tokens[j] in ENGLISH_VALUE and tokens[j] == words[-1] and following in ENGLISH_SCALE:
                j += 1                                      # "two two thousand", "forty forty lakh": a word said twice
                continue
            if words and words[-1] in ENGLISH_ORDINAL and (tokens[j] in ENGLISH_VALUE or tokens[j] in ENGLISH_SCALE):
                break                                       # "class tenth ten thousand": an ordinal ends a number
            if (tokens[j] in ENGLISH_TENS and words and words[-1] in ENGLISH_VALUE
                    and (ENGLISH_VALUE[words[-1]] < 20 or words[-1] in ENGLISH_TENS)
                    and (any(w in ENGLISH_SCALE for w in words) or any(t in ENGLISH_SCALE for t in tokens[j:j + 3]))):
                break                                       # "two thousand eighteen thirty-five", "fifty sixty seventy thousand"
            if (tokens[j] in ENGLISH_VALUE and words and words[-1] in ENGLISH_VALUE and ENGLISH_VALUE[words[-1]] < 20
                    and ENGLISH_VALUE[tokens[j]] < 20):
                break                                       # "four three hundred seven", "five eleven two thousand one": a new number
            if tokens[j] in ENGLISH_VALUE or tokens[j] in ENGLISH_SCALE:
                words.append(tokens[j])
            elif tokens[j] == "second" and words and words[-1] in ENGLISH_TENS:
                words.append("two")                         # "twenty-second"; alone it is a time unit
            elif tokens[j] == "and" and words and words[-1] in ENGLISH_SCALE and following in ENGLISH_VALUE:
                k = j + 1                                   # "two hundred and six" goes on; "two crore and ten lakh" are two numbers
                while k < len(tokens) and tokens[k] in ENGLISH_VALUE:
                    k += 1
                if words[-1] != "hundred" and k < len(tokens) and ENGLISH_SCALE.get(tokens[k], 0) >= 1000:
                    break
            elif not (tokens[j] == "," and words and ENGLISH_SCALE.get(words[-1], 0) >= 1000 and following in ENGLISH_VALUE
                      and any(t in ENGLISH_SCALE for t in tokens[j + 2:j + 5])):
                break                                       # "five thousand, two hundred" is one number; "... hundred, seven months" is not
            j += 1
        i = j
        if any(w in ENGLISH_SCALE for w in words):
            total = group = 0
            last_scale = None
            for w in words:
                if w in ENGLISH_VALUE:
                    group += ENGLISH_VALUE[w]
                elif w == "hundred":
                    if group >= 100:                        # "twelve hundred fifteen hundred": two numbers
                        values.append(total + group)
                        total, group, last_scale = 0, 0, None
                    group = max(group, 1) * 100
                else:
                    if last_scale is not None and ENGLISH_SCALE[w] >= last_scale:      # "forty thousand and twelve thousand"
                        values.append(total)
                        total = 0
                    total += max(group, 1) * ENGLISH_SCALE[w]
                    group, last_scale = 0, ENGLISH_SCALE[w]
            values.append(total + group)
            continue
        if len(words) >= 2 and all(ENGLISH_VALUE[w] < 10 for w in words):
            continue                                        # a spoken digit string
        parts = []                                          # "twenty three" is one part, "fifty sixty" two
        for w in words:
            v = ENGLISH_VALUE[w]
            if parts and parts[-1] >= 20 and parts[-1] % 10 == 0 and v < 10:
                parts[-1] += v
            else:
                parts.append(v)
        if years and len(parts) == 2 and 10 <= parts[0] <= 21 and parts[1] >= 10:
            values.append(parts[0] * 100 + parts[1])        # "nineteen ninety four", "twenty twenty three"
        else:
            values += parts
    return values


# Numbers of the Hindi sentence that the English does not have, and amounts moved out of the
# Indian system. A translation that drops "पचहत्तर हज़ार" or turns "पाँच लाख" into "five million"
# reads well, so only a comparison of the values finds it.
def number_issues(hindi, english):
    # "twenty twenty-five" can be the year or "twenty, twenty-five minutes": both readings count
    found, have, lost = [], [], []
    for values in (english_numbers(english), english_numbers(english, years=False)):
        have += values
        have += [a + b for a, b in zip(values, values[1:])]            # "दो करोड़ दस लाख" is one number, "two crore and ten lakh" two
        have += [a * 100 + b for a, b in zip(values, values[1:]) if 1 <= a <= 9 and 10 <= b <= 99]   # "three seventy" for 370
    digits = "".join(str(v) if isinstance(v, int) and 0 <= v <= 9 else " " for v in english_numbers(english))
    have += [int(run[k:k + n]) for run in digits.split() for n in range(2, len(run) + 1)
             for k in range(len(run) - n + 1)]              # "one one two" for एक सौ बारह
    items = _hindi_number_items(hindi)
    joined = {a + b for (a, _), (b, _) in zip(items, items[1:])}        # "दो हजार से चौदा": the English may read it as one number
    for value, bare in dict.fromkeys(items):                            # a number said twice needs to be there once
        short = next((value // scale for scale in (10000000, 100000, 1000, 100)       # "two or five thousand" for 2000, 5000
                      if value % scale == 0 and value // scale < 100
                      and any(e != value and e >= scale and e % scale == 0 for e in have)), None)
        match = next((e for e in have if e == value or e == short
                      or (1000 <= value <= 2100 and 10 <= e < 100 and value % 100 == e)        # "2021-22"
                      or (value > 100 and 0 < value % 100 < 10 and e == value - value % 10)    # "पाँच सौ एक बार", "पाँच हज़ार दो फोटो"
                      or (value % 100 == 0 and value < e < value + 100)                        # a tens word the table does not know
                      or (bare and e >= value and e % value == 0)), None)
        if match is None and not any(e in have for e in joined if any(v == value for v, _ in items)):
            lost.append(value)
    for _, _, digits in digit_runs(hindi, 2):               # "सीट चार शून्य" is 40, not 400
        if len(digits) == 2 and "0" in digits and digits not in english_digit_strings(english, 2) \
                and (digits[0] == "0" or int(digits) not in english_numbers(english)):
            lost.append(digits)
    if lost:
        found.append("number differs (" + " ".join(str(v) for v in lost) + " not in the English)")
    # Amounts stay in the Indian system: where the Hindi says लाख or करोड़, the English must say lakh or crore,
    # not a million, a hundred thousand or figures alone.
    said = {part for w in tokenize(hindi) for part in nfold(w).split()}
    low = english.lower()
    for hindi_word, pattern, name in ((fold("लाख"), r"\blakhs?\b|\blacs?\b", "lakh"),
                                      (fold("करोड़"), r"\bcrores?\b", "crore")):
        if hindi_word in said and not re.search(pattern, low):
            found.append(f"{name} not kept as {name}")
    return found


# What looks wrong with one translation, as short strings; empty when nothing does.
def issues(hindi, english):
    found = []
    words = re.findall(r"[a-z']+", english.lower())
    if not words:
        return ["empty"]
    roman = sum(w in ROMAN_HINDI for w in re.findall(r"[a-z']+", english.lower().replace("chow mein", "")))
    if roman >= 2 and roman / len(words) >= 0.06:
        found.append("not English")
    # Every digit string spoken in Hindi must be in the English, digit for digit. Extra figures in
    # the English are fine: the model may write a year or an amount ("2022", "Rs 400") in figures.
    available = english_digit_strings(english)
    lost = []
    counted = ({str(v) for v in english_numbers(english) if isinstance(v, int) and v < 10}
               | {DIGIT_OF_ENGLISH[w] for w in words if w in DIGIT_OF_ENGLISH})
    for _, _, digits in digit_runs(hindi, 3):
        if digits in available:
            available.remove(digits)
        elif any(digits in a for a in available):
            pass                                            # inside a longer string: "nineteen ninety one zero four zero three"
        elif len(digits) == 3 and all(d in counted for d in digits):
            pass                                            # counting, not a code: "three, four or five kilometres"
        elif len(digits) <= 4 and set(digits) <= set("123"):
            pass                                            # "दो एक दो एक लोग", "एक एक दो दिन": a couple, not a code
        else:
            lost.append(digits)
    if lost:
        found.append(f"digits differ ({' '.join(lost)} not in the English)")
    found += number_issues(hindi, english)
    n_hindi = len(tokenize(hindi))
    if n_hindi >= 6 and not 0.4 <= len(words) / n_hindi <= 3.0:
        found.append("length")
    return found


# Letters of any script but Latin in an English line: Devanagari, the other Indian scripts, Arabic...
# ("Khसरा" gives स and र). Each is a word the translator copied or half-transliterated instead of translating.
def foreign_letters(english):
    return [c for c in english if c.isalpha() and not c.isascii()
            and not unicodedata.name(c, "").startswith("LATIN")]


# Spoken fractions: सवा / साढ़े / पौने before a number (सवा तीन 3¼, साढ़े दस 10½, पौने नौ 8¾; with बजे a clock time, 3:15,
# 10:30, 8:45) and डेढ़ / ढाई on their own (1½, 2½; डेढ़ बजे 1:30). Before सौ / हज़ार / लाख / करोड़ they make an amount, which
# model_input already sends as a figure and the number check covers, so those are left out here.
FRACTION_OF_NUMBER = {fold("सवा"): 0.25, fold("साढ़े"): 0.5, fold("पौने"): -0.25, fold("पोने"): -0.25}
FRACTION_ALONE = {fold("डेढ़"): 1.5, fold("ढाई"): 2.5, fold("अढ़ाई"): 2.5}
# After a fraction, सो and सय are सौ ("डेढ़ सो", "ढाई सय"), not "so" or "sleep".
SCALE_AFTER_FRACTION = set(HINDI_SCALE) | {fold("सो"), fold("सय")}


# [(the Hindi words, their value)] for every spoken fraction that is not part of an amount. A multiplier within
# the next few words makes it an amount or a range of amounts ("डेढ़ से दो हजार", "साढ़े सात आठ हजार"): left out.
def spoken_fractions(hindi):
    words = [fold(w) for w in tokenize(hindi)]
    shown = tokenize(hindi)
    found = {}
    for i, w in enumerate(words):
        if any(x in SCALE_AFTER_FRACTION for x in words[i + 1:i + 4]):
            continue
        after = words[i + 1] if i + 1 < len(words) else None
        if w in FRACTION_OF_NUMBER and after is not None:
            n = HINDI_NUMBER.get(after, DIGIT_OF.get(after))
            if not isinstance(n, int) or n == 0:
                continue
            found.setdefault(n + FRACTION_OF_NUMBER[w], f"{shown[i]} {shown[i + 1]}")
        elif w in FRACTION_ALONE:
            found.setdefault(FRACTION_ALONE[w], shown[i])
    return [(text, value) for value, text in found.items()]


# Regular expressions, on lower-case English with hyphens as spaces, that say `value` (3.5: "3.5", "3½",
# "three and a half", "3:30", "half past three", "three thirty"...).
def _fraction_forms(value):
    from preprocessor.model_input import number_words
    whole = int(value)
    part = round(value - whole, 2)
    def said(n):
        return [str(n)] + ([number_words(n).replace("-", " ")] if n > 0 else [])
    decimal = {0.25: "25", 0.5: "50?", 0.75: "75"}[part]
    sign = {0.25: "¼", 0.5: "½", 0.75: "¾"}[part]
    slash = {0.25: "1/4", 0.5: "1/2", 0.75: "3/4"}[part]
    words = {0.25: r"and (?:a |one )?(?:quarter|fourth)", 0.5: r"and (?:a )?half",
             0.75: r"and three (?:quarters?|fourths?)"}[part]
    minutes, minute_words = {0.25: ("15", "fifteen"), 0.5: ("30", "thirty"), 0.75: ("45", "forty five")}[part]
    forms = [rf"(?<![\d.]){whole}\.{decimal}(?!\d)", rf"(?<!\d){whole} ?{sign}", rf"(?<!\d){whole} {slash}(?!\d)",
             rf"(?<![\d.]){whole}[:.]{minutes}(?!\d)"]
    for n in said(whole):
        forms += [rf"\b{n} {words}\b", rf"\b{n} \w+ {words}\b", rf"\b{n} {minute_words}\b"]
        if part == 0.25:
            forms.append(rf"\bquarter past {n}\b")
        if part == 0.5:
            forms.append(rf"\bhalf past {n}\b")
    if part == 0.75:
        for n in said(whole + 1) + (said(1) if whole == 12 else []):
            forms.append(rf"\bquarter to {n}\b")
    if whole == 1 and part == 0.5:
        forms.append(r"\ban? \w+ and a half\b")                       # "an hour and a half"
    return [re.compile(f) for f in forms]


# Spoken fractions of the Hindi (सवा तीन, साढ़े दस बजे, पौने नौ, डेढ़, ढाई) that the English does not say.
def fraction_issues(hindi, english):
    text = re.sub(r"\s+", " ", re.sub(r"[-–]", " ", english.lower()))
    lost = [words for words, value in spoken_fractions(hindi)
            if not any(form.search(text) for form in _fraction_forms(value))]
    return [f"fraction differs ({', '.join(lost)} not in the English)"] if lost else []


# `issues` plus the script and fraction checks: what looks wrong with one English line, as short strings.
def check_english(hindi, english):
    found = issues(hindi, english)
    if foreign_letters(english):
        found.append("not Latin script")
    return found + fraction_issues(hindi, english)

class Translator:
    name = "indictrans2"

    def __init__(self, device="cuda", batch_size=24, beams=5):
        from IndicTransToolkit.processor import IndicProcessor
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        self.device = device if torch.cuda.is_available() else "cpu"
        self.batch_size, self.beams = batch_size, beams
        self.tokenizer = AutoTokenizer.from_pretrained(REPO, revision=REVISION, trust_remote_code=True)
        dtype = torch.float16 if self.device == "cuda" else torch.float32
        self.model = AutoModelForSeq2SeqLM.from_pretrained(REPO, revision=REVISION, trust_remote_code=True,
                                                           torch_dtype=dtype).to(self.device).eval()
        self.processor = IndicProcessor(inference=True)
        self.source = f"{REPO}@{REVISION}"

    # Plain model call for a list of Hindi sentences, in the order given.
    def _translate(self, sentences):
        order = sorted(range(len(sentences)), key=lambda i: len(sentences[i]))        # similar lengths together
        out = [""] * len(sentences)
        for b in range(0, len(order), self.batch_size):
            batch_ids = order[b:b + self.batch_size]
            batch = self.processor.preprocess_batch([sentences[i] for i in batch_ids], src_lang="hin_Deva", tgt_lang="eng_Latn")
            encoded = self.tokenizer(batch, truncation=True, padding="longest", return_tensors="pt",
                                     return_attention_mask=True).to(self.device)
            with torch.no_grad():
                generated = self.model.generate(**encoded, use_cache=True, min_length=0, max_length=256,
                                                num_beams=self.beams, num_return_sequences=1)
            decoded = self.tokenizer.batch_decode(generated, skip_special_tokens=True, clean_up_tokenization_spaces=True)
            for i, text in zip(batch_ids, self.processor.postprocess_batch(decoded, lang="eng_Latn")):
                out[i] = " ".join(text.split())
        return out

    # English for each Hindi sentence, with digit strings protected.
    def translate(self, sentences):
        protected = [protect_digits(s) for s in sentences]
        english = self._translate([text for text, _ in protected])
        out = []
        for hindi, text, (_, figures) in zip(sentences, english, protected):
            text = restore_digits(text, figures)[0]
            if text and text[-1] not in ".?!\"'":                     # the model sometimes leaves the full stop out
                text += "?" if hindi.rstrip().endswith("?") else "."
            out.append(text)
        return out
