# Hindi number / date / time rendering in three parallel forms.
#
# Every public helper returns a Triple:
#     hi   Devanagari, written the way it is spoken (IndicVoices Level 1)
#     rom  Hinglish romanisation, for a speaker who reads Latin script faster
#     en   English, as a human translator would render it (Indian English:
#          lakh and crore are kept, as the problem statement itself uses them)
#
# No digits ever appear in `hi`.  `en` keeps digits only where English speech
# would normally use them (years, plain counts stay as words here too, so the
# English side is safe to feed to a TTS without a normaliser).

from collections import namedtuple

Triple = namedtuple("Triple", "hi rom en")


def T(hi, rom, en):
    return Triple(hi, rom, en)


# --------------------------------------------------------------------------
# 0-99: the irregular core of Hindi counting
# --------------------------------------------------------------------------

_UNITS = [
    ("शून्य", "shoonya", "zero"),
    ("एक", "ek", "one"),
    ("दो", "do", "two"),
    ("तीन", "teen", "three"),
    ("चार", "chaar", "four"),
    ("पाँच", "paanch", "five"),
    ("छह", "chhah", "six"),
    ("सात", "saat", "seven"),
    ("आठ", "aath", "eight"),
    ("नौ", "nau", "nine"),
    ("दस", "das", "ten"),
    ("ग्यारह", "gyaarah", "eleven"),
    ("बारह", "baarah", "twelve"),
    ("तेरह", "terah", "thirteen"),
    ("चौदह", "chaudah", "fourteen"),
    ("पंद्रह", "pandrah", "fifteen"),
    ("सोलह", "solah", "sixteen"),
    ("सत्रह", "satrah", "seventeen"),
    ("अठारह", "athaarah", "eighteen"),
    ("उन्नीस", "unnees", "nineteen"),
    ("बीस", "bees", "twenty"),
    ("इक्कीस", "ikkees", "twenty-one"),
    ("बाईस", "baaees", "twenty-two"),
    ("तेईस", "teyees", "twenty-three"),
    ("चौबीस", "chaubees", "twenty-four"),
    ("पच्चीस", "pachchees", "twenty-five"),
    ("छब्बीस", "chhabbees", "twenty-six"),
    ("सत्ताईस", "sattaees", "twenty-seven"),
    ("अट्ठाईस", "atthaees", "twenty-eight"),
    ("उनतीस", "untees", "twenty-nine"),
    ("तीस", "tees", "thirty"),
    ("इकतीस", "ikattees", "thirty-one"),
    ("बत्तीस", "battees", "thirty-two"),
    ("तैंतीस", "taintees", "thirty-three"),
    ("चौंतीस", "chauntees", "thirty-four"),
    ("पैंतीस", "paintees", "thirty-five"),
    ("छत्तीस", "chhattees", "thirty-six"),
    ("सैंतीस", "saintees", "thirty-seven"),
    ("अड़तीस", "adtees", "thirty-eight"),
    ("उनतालीस", "untaalees", "thirty-nine"),
    ("चालीस", "chaalees", "forty"),
    ("इकतालीस", "ikataalees", "forty-one"),
    ("बयालीस", "bayaalees", "forty-two"),
    ("तैंतालीस", "taintaalees", "forty-three"),
    ("चवालीस", "chawaalees", "forty-four"),
    ("पैंतालीस", "paintaalees", "forty-five"),
    ("छियालीस", "chhiyaalees", "forty-six"),
    ("सैंतालीस", "saintaalees", "forty-seven"),
    ("अड़तालीस", "adtaalees", "forty-eight"),
    ("उनचास", "unchaas", "forty-nine"),
    ("पचास", "pachaas", "fifty"),
    ("इक्यावन", "ikyaavan", "fifty-one"),
    ("बावन", "baavan", "fifty-two"),
    ("तिरपन", "tirpan", "fifty-three"),
    ("चौवन", "chauvan", "fifty-four"),
    ("पचपन", "pachpan", "fifty-five"),
    ("छप्पन", "chhappan", "fifty-six"),
    ("सत्तावन", "sattaavan", "fifty-seven"),
    ("अट्ठावन", "atthaavan", "fifty-eight"),
    ("उनसठ", "unsath", "fifty-nine"),
    ("साठ", "saath", "sixty"),
    ("इकसठ", "iksath", "sixty-one"),
    ("बासठ", "baasath", "sixty-two"),
    ("तिरसठ", "tirsath", "sixty-three"),
    ("चौंसठ", "chaunsath", "sixty-four"),
    ("पैंसठ", "painsath", "sixty-five"),
    ("छियासठ", "chhiyaasath", "sixty-six"),
    ("सड़सठ", "sadsath", "sixty-seven"),
    ("अड़सठ", "adsath", "sixty-eight"),
    ("उनहत्तर", "unhattar", "sixty-nine"),
    ("सत्तर", "sattar", "seventy"),
    ("इकहत्तर", "ikhattar", "seventy-one"),
    ("बहत्तर", "bahattar", "seventy-two"),
    ("तिहत्तर", "tihattar", "seventy-three"),
    ("चौहत्तर", "chauhattar", "seventy-four"),
    ("पचहत्तर", "pachhattar", "seventy-five"),
    ("छिहत्तर", "chhihattar", "seventy-six"),
    ("सतहत्तर", "sathattar", "seventy-seven"),
    ("अठहत्तर", "athhattar", "seventy-eight"),
    ("उन्यासी", "unyaasee", "seventy-nine"),
    ("अस्सी", "assee", "eighty"),
    ("इक्यासी", "ikyaasee", "eighty-one"),
    ("बयासी", "bayaasee", "eighty-two"),
    ("तिरासी", "tiraasee", "eighty-three"),
    ("चौरासी", "chauraasee", "eighty-four"),
    ("पचासी", "pachaasee", "eighty-five"),
    ("छियासी", "chhiyaasee", "eighty-six"),
    ("सत्तासी", "sattaasee", "eighty-seven"),
    ("अट्ठासी", "atthaasee", "eighty-eight"),
    ("नवासी", "navaasee", "eighty-nine"),
    ("नब्बे", "nabbe", "ninety"),
    ("इक्यानवे", "ikyaanave", "ninety-one"),
    ("बानवे", "baanave", "ninety-two"),
    ("तिरानवे", "tiraanave", "ninety-three"),
    ("चौरानवे", "chauraanave", "ninety-four"),
    ("पंचानवे", "panchaanave", "ninety-five"),
    ("छियानवे", "chhiyaanave", "ninety-six"),
    ("सत्तानवे", "sattaanave", "ninety-seven"),
    ("अट्ठानवे", "atthaanave", "ninety-eight"),
    ("निन्यानवे", "ninyaanave", "ninety-nine"),
]

_SCALES = [
    (10000000, ("करोड़", "karod", "crore")),
    (100000, ("लाख", "laakh", "lakh")),
    (1000, ("हज़ार", "hazaar", "thousand")),
    (100, ("सौ", "sau", "hundred")),
]


# 0-99 as words; anything larger falls through to the full converter.
def small(n):
    if n >= 100:
        return num(n)
    hi, rom, en = _UNITS[n]
    return T(hi, rom, en)


# Any non-negative integer up to 99,99,99,999 as spoken words.
#
# Indian grouping, and the same grouping is kept in English, which is how
# the amount is actually said in Indian English ("forty-four lakh fifty
# thousand").
def num(n):
    n = int(n)
    if n < 100:
        return small(n)
    hi, rom, en = [], [], []
    rest = n
    for value, (s_hi, s_rom, s_en) in _SCALES:
        if rest >= value:
            count = rest // value
            rest = rest % value
            c = small(count) if count < 100 else num(count)
            hi += [c.hi, s_hi]
            rom += [c.rom, s_rom]
            en += [c.en, s_en]
    if rest:
        c = small(rest)
        hi.append(c.hi)
        rom.append(c.rom)
        en.append(c.en)
    return T(" ".join(hi), " ".join(rom), " ".join(en))


# An amount with the currency word attached.
def rupees(n):
    w = num(n)
    return T(w.hi + " रुपये", w.rom + " rupaye", w.en + " rupees")


# Half-amounts, which Hindi has dedicated words for and English does not.
# n_times_2 is twice the value, so 7 means 3.5, 5 means 2.5, 3 means 1.5.
def half(n_times_2):
    if n_times_2 % 2 == 0:
        return num(n_times_2 // 2)
    whole = n_times_2 // 2
    if whole == 1:
        return T("डेढ़", "dedh", "one and a half")
    if whole == 2:
        return T("ढाई", "dhaai", "two and a half")
    w = small(whole)
    return T("साढ़े " + w.hi, "saadhe " + w.rom, w.en + " and a half")


# Half-amounts with a scale word: साढ़े तीन सौ, ढाई लाख, डेढ़ करोड़.
def half_scaled(n_times_2, scale):
    scale_words = {
        "sau": ("सौ", "sau", "hundred"),
        "hazaar": ("हज़ार", "hazaar", "thousand"),
        "laakh": ("लाख", "laakh", "lakh"),
        "karod": ("करोड़", "karod", "crore"),
    }
    s_hi, s_rom, s_en = scale_words[scale]
    h = half(n_times_2)
    if n_times_2 % 2 == 0:
        return T(f"{h.hi} {s_hi}", f"{h.rom} {s_rom}", f"{h.en} {s_en}")
    whole = n_times_2 // 2
    if whole == 1:
        en = f"one and a half {s_en}"
    elif whole == 2:
        en = f"two and a half {s_en}"
    else:
        en = f"{small(whole).en} and a half {s_en}"
    return T(f"{h.hi} {s_hi}", f"{h.rom} {s_rom}", en)


# 9.2 -> नौ दशमलव दो / nine point two.
def decimal(whole, frac):
    w, f = small(whole), small(frac)
    return T(f"{w.hi} दशमलव {f.hi}", f"{w.rom} dashamalav {f.rom}",
             f"{w.en} point {f.en}")


# --------------------------------------------------------------------------
# Digit strings: phone numbers, account numbers, PNRs, policy numbers
# --------------------------------------------------------------------------

_LETTERS = {
    "A": ("ए", "e", "A"), "B": ("बी", "bee", "B"), "C": ("सी", "see", "C"),
    "D": ("डी", "dee", "D"), "E": ("ई", "ee", "E"), "F": ("एफ़", "ef", "F"),
    "G": ("जी", "jee", "G"), "H": ("एच", "aich", "H"), "I": ("आई", "aaee", "I"),
    "J": ("जे", "je", "J"), "K": ("के", "ke", "K"), "L": ("एल", "el", "L"),
    "M": ("एम", "em", "M"), "N": ("एन", "en", "N"), "O": ("ओ", "o", "O"),
    "P": ("पी", "pee", "P"), "Q": ("क्यू", "kyoo", "Q"), "R": ("आर", "aar", "R"),
    "S": ("एस", "es", "S"), "T": ("टी", "tee", "T"), "U": ("यू", "yoo", "U"),
    "V": ("वी", "vee", "V"), "W": ("डब्ल्यू", "dablyoo", "W"),
    "X": ("एक्स", "eks", "X"), "Y": ("वाई", "waaee", "Y"), "Z": ("ज़ेड", "zed", "Z"),
}


def _char(ch):
    if ch.isdigit():
        return small(int(ch))
    return T(*_LETTERS[ch.upper()])


# Read a code out character by character, with commas where a speaker breathes.
#
# digits("8807654432", [3, 3, 4]) ->
#     आठ आठ शून्य, सात छह पाँच, चार चार तीन दो
def digits(s, groups=None):
    s = str(s).replace(" ", "")
    if groups is None:
        groups = [len(s)]
    hi_parts, rom_parts, en_parts = [], [], []
    i = 0
    for g in groups:
        chunk = s[i:i + g]
        i += g
        if not chunk:
            break
        cs = [_char(c) for c in chunk]
        hi_parts.append(" ".join(c.hi for c in cs))
        rom_parts.append(" ".join(c.rom for c in cs))
        en_parts.append(" ".join(c.en for c in cs))
    if i < len(s):
        cs = [_char(c) for c in s[i:]]
        hi_parts.append(" ".join(c.hi for c in cs))
        rom_parts.append(" ".join(c.rom for c in cs))
        en_parts.append(" ".join(c.en for c in cs))
    return T(", ".join(hi_parts), ", ".join(rom_parts), ", ".join(en_parts))


# --------------------------------------------------------------------------
# Dates and times
# --------------------------------------------------------------------------

_MONTHS = [
    ("जनवरी", "janvaree", "January"),
    ("फ़रवरी", "farvaree", "February"),
    ("मार्च", "maarch", "March"),
    ("अप्रैल", "aprail", "April"),
    ("मई", "maee", "May"),
    ("जून", "joon", "June"),
    ("जुलाई", "julaaee", "July"),
    ("अगस्त", "agast", "August"),
    ("सितंबर", "sitambar", "September"),
    ("अक्टूबर", "aktoobar", "October"),
    ("नवंबर", "navambar", "November"),
    ("दिसंबर", "disambar", "December"),
]

_ORDINAL_EN = {
    1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth",
    7: "seventh", 8: "eighth", 9: "ninth", 10: "tenth", 11: "eleventh",
    12: "twelfth", 13: "thirteenth", 14: "fourteenth", 15: "fifteenth",
    16: "sixteenth", 17: "seventeenth", 18: "eighteenth", 19: "nineteenth",
    20: "twentieth", 21: "twenty-first", 22: "twenty-second",
    23: "twenty-third", 24: "twenty-fourth", 25: "twenty-fifth",
    26: "twenty-sixth", 27: "twenty-seventh", 28: "twenty-eighth",
    29: "twenty-ninth", 30: "thirtieth", 31: "thirty-first",
}


def month(m):
    return T(*_MONTHS[m - 1])


# 27 February -> सत्ताईस फ़रवरी / the twenty-seventh of February.
def date(day, m):
    d, mo = small(day), month(m)
    return T(f"{d.hi} {mo.hi}", f"{d.rom} {mo.rom}",
             f"the {_ORDINAL_EN[day]} of {mo.en}")


# Used for "the 28th of last month" style references.
def day_ordinal(day):
    d = small(day)
    return T(f"{d.hi} तारीख़", f"{d.rom} taareekh", f"the {_ORDINAL_EN[day]}")


_WEEKDAYS = [
    ("सोमवार", "somvaar", "Monday"),
    ("मंगलवार", "mangalvaar", "Tuesday"),
    ("बुधवार", "budhvaar", "Wednesday"),
    ("गुरुवार", "guruvaar", "Thursday"),
    ("शुक्रवार", "shukravaar", "Friday"),
    ("शनिवार", "shanivaar", "Saturday"),
    ("रविवार", "ravivaar", "Sunday"),
]


def weekday(i):
    return T(*_WEEKDAYS[i])


# Spoken clock time.  minute may be 0, 15, 30 or 45.
#
# part is one of "subah", "dopahar", "shaam", "raat" or None.
def clock(hour, minute=0, part=None):
    # An hour only makes sense with some parts of the day; if a scenario asks
    # for a mismatch, move the hour into the range that part really covers.
    if part is not None:
        ok = {"subah": [5, 6, 7, 8, 9, 10, 11], "dopahar": [12, 1, 2, 3],
              "shaam": [4, 5, 6, 7], "raat": [8, 9, 10, 11, 12, 1, 2]}[part]
        if hour not in ok:
            hour = ok[hour % len(ok)]
    h = small(hour)
    if minute == 0:
        hi, rom = f"{h.hi} बजे", f"{h.rom} baje"
        en = f"{h.en} o'clock"
    elif minute == 15:
        hi, rom = f"सवा {h.hi} बजे", f"sawa {h.rom} baje"
        en = f"quarter past {h.en}"
    elif minute == 30:
        if hour == 1:
            hi, rom = "डेढ़ बजे", "dedh baje"
        elif hour == 2:
            hi, rom = "ढाई बजे", "dhaai baje"
        else:
            hi, rom = f"साढ़े {h.hi} बजे", f"saadhe {h.rom} baje"
        en = f"half past {h.en}"
    elif minute == 45:
        nxt = small(hour + 1 if hour < 12 else 1)
        hi, rom = f"पौने {nxt.hi} बजे", f"paune {nxt.rom} baje"
        en = f"quarter to {nxt.en}"
    else:
        raise ValueError("minute must be 0, 15, 30 or 45")
    parts = {
        "subah": ("सुबह", "subah", "in the morning"),
        "dopahar": ("दोपहर", "dopahar", "in the afternoon"),
        "shaam": ("शाम", "shaam", "in the evening"),
        "raat": ("रात", "raat", "at night"),
    }
    if part:
        p_hi, p_rom, p_en = parts[part]
        return T(f"{p_hi} {hi}", f"{p_rom} {rom}", f"{en} {p_en}")
    return T(hi, rom, en)


# Interest-rate style percentages, halves included.
def percent(n_times_2):
    h = half(n_times_2)
    return T(f"{h.hi} परसेंट", f"{h.rom} percent", f"{h.en} percent")


# --------------------------------------------------------------------------
# Two more ways a speaker reads a code out
# --------------------------------------------------------------------------
#
# Switching to English for figures is ordinary Hindi speech, not an
# affectation: an account number given as "four two one zero" in the middle of
# a Hindi sentence is what most people actually say.  The corpus carries all
# three ways of doing it.
#
#   digits      चार दो एक शून्य   said in Hindi
#   digits_en   फ़ोर टू वन ज़ीरो   said in English, written as it is said
#   digits_fig  4210              left as a figure on the page
#
# digits_fig is the one slot whose Hindi and Hinglish are not the same string
# in two scripts, and that is deliberate.  A figure tells a speaker nothing
# about whether to read it in Hindi or English, so the Hinglish line pins the
# pronunciation and the recording sheet tells the speaker to follow it.

_EN_DIGIT = {
    "0": ("ज़ीरो", "zero", "zero"), "1": ("वन", "one", "one"),
    "2": ("टू", "two", "two"), "3": ("थ्री", "three", "three"),
    "4": ("फ़ोर", "four", "four"), "5": ("फ़ाइव", "five", "five"),
    "6": ("सिक्स", "six", "six"), "7": ("सेवन", "seven", "seven"),
    "8": ("एट", "eight", "eight"), "9": ("नाइन", "nine", "nine"),
}


# Split a code into the chunks a speaker breathes between.
def _grouped(s, groups):
    s = str(s).replace(" ", "")
    if groups is None:
        groups = [len(s)]
    out, i = [], 0
    for g in groups:
        if i >= len(s):
            break
        out.append(s[i:i + g])
        i += g
    if i < len(s):
        out.append(s[i:])
    return out


def _en_chars(chunk):
    return [_EN_DIGIT[c] if c.isdigit() else _LETTERS[c.upper()] for c in chunk]


# A code read out in English, written the way it is said.
#
# digits_en("4210") -> फ़ोर टू वन ज़ीरो / four two one zero
def digits_en(s, groups=None):
    hi, rom, en = [], [], []
    for chunk in _grouped(s, groups):
        cs = _en_chars(chunk)
        hi.append(" ".join(c[0] for c in cs))
        rom.append(" ".join(c[1] for c in cs))
        en.append(" ".join(c[2] for c in cs))
    return T(", ".join(hi), ", ".join(rom), ", ".join(en))


# A code left as a figure, with the Hinglish saying how to read it.
#
# digits_fig("8807654432", [3, 3, 4]) ->
#     880 765 4432 / eight eight zero, seven six five, four four three two
def digits_fig(s, groups=None):
    chunks = _grouped(s, groups)
    rom = [" ".join(c[1] for c in _en_chars(chunk)) for chunk in chunks]
    # The groups are comma-separated on both sides, so the figure breaks where
    # the Hinglish breathes and the two lines still line up comma for comma.
    figure = ", ".join(chunks)
    return T(figure, ", ".join(rom), figure)
