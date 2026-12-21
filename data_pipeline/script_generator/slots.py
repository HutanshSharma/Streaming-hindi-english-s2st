# Slot builders shared by the scenario packs.
#
# These exist so that the facts inside one script hang together: the figure a
# speaker corrects themselves on is close enough to the first figure to be a
# believable slip, a total is really the rate times the quantity, and the second
# date in a complaint falls after the first.

import entities as E
from hindi_num import (T, Triple, clock, date, day_ordinal, decimal, digits,
                       digits_en, digits_fig, half, half_scaled, month, num,
                       percent, rupees, small, weekday)


# --------------------------------------------------------------------------
# Codes a speaker reads out
# --------------------------------------------------------------------------

# A code gets spoken three ways in real Hindi, and the corpus carries all of
# them: "hi" uses the Hindi number words, "en" the English ones a speaker
# switches to mid-sentence, and "fig" leaves the figure on the page with the
# Hinglish line giving the pronunciation.
#
# style defaults to "hi", so a scenario written before this existed draws
# exactly the numbers it drew before -- none of these helpers touches the rng
# on account of the style.  A scenario picks its style once, in build(), and
# passes it to every code it draws, so a script never reads one number in
# Hindi and the next in English.
_STYLES = {"hi": digits, "en": digits_en, "fig": digits_fig}


# Pick one way of reading codes out, for a whole script at a time.
def code_style(rng, weights=(5, 3, 2)):
    return rng.choices(("hi", "en", "fig"), weights=weights)[0]


# A ten-digit mobile number, read in 3-3-4 groups the way people say it.
def phone(rng, style="hi"):
    s = str(rng.choice([6, 7, 8, 9])) + "".join(
        str(rng.randrange(10)) for _ in range(9))
    return _STYLES[style](s, [3, 3, 4])


def last4(rng, style="hi"):
    return _STYLES[style]("".join(str(rng.randrange(10)) for _ in range(4)))


def numeric_code(rng, n, groups=None, style="hi"):
    return _STYLES[style](
        "".join(str(rng.randrange(10)) for _ in range(n)), groups)


_STATE_CODES = ["UP", "MP", "DL", "RJ", "HR", "PB", "GJ", "KA", "MH", "BR",
                "CG", "UK", "JH", "WB", "AP", "TN", "OD", "HP", "AS", "KL"]


# A registration the way it is actually read out: UP 32 AB 1234.
def vehicle_reg(rng, style="hi"):
    state = rng.choice(_STATE_CODES)
    district = f"{rng.randrange(1, 99):02d}"
    series = "".join(rng.choice("ABCDEFGHJKLMNPRSTUVWXYZ") for _ in range(2))
    number = "".join(str(rng.randrange(10)) for _ in range(4))
    return _STYLES[style](state + district + series + number, [2, 2, 2, 4])


# Policy and file numbers: a few letters, then digits.
def alpha_code(rng, letters, figures, groups=None, style="hi"):
    ls = "".join(rng.choice("ABCDEFGHJKLMNPRSTVWXYZ") for _ in range(letters))
    ds = "".join(str(rng.randrange(10)) for _ in range(figures))
    return _STYLES[style](ls + ds, groups)


# --------------------------------------------------------------------------
# Money
# --------------------------------------------------------------------------

# A plain rupee amount in words, plus the integer it came from.
def money(rng, low, high, step=100):
    n = rng.randrange(low // step, high // step + 1) * step
    return num(n), n


def lakh_amount(rng, low_lakh, high_lakh, step_lakh=1):
    lakhs = rng.randrange(low_lakh, high_lakh + 1, step_lakh)
    return num(lakhs * 100000), lakhs * 100000


# A believable wrong figure: the sort of number someone says and takes back.
#
# Returns (wrong_words, right_words).  The wrong one is near the right one,
# so the self-correction sounds like a slip and not a different fact.
def slip(rng, value, kind="lakh"):
    if kind == "lakh":
        lakhs = value // 100000
        delta = rng.choice([-2, -1, 1, 2])
        wrong = max(1, lakhs + delta) * 100000
    elif kind == "thousand":
        th = value // 1000
        delta = rng.choice([-2, -1, 1, 2])
        wrong = max(1, th + delta) * 1000
    else:
        delta = rng.choice([-2, -1, 1, 2])
        wrong = max(1, value + delta)
    return num(wrong), num(value)


# --------------------------------------------------------------------------
# Dates, kept in a sensible order
# --------------------------------------------------------------------------

_MONTH_LEN = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


# A second date that really does fall after the first.
def date_after(rng, d, m, min_gap=3, max_gap=25):
    gap = rng.randrange(min_gap, max_gap + 1)
    d2, m2 = d + gap, m
    while d2 > _MONTH_LEN[m2 - 1]:
        d2 -= _MONTH_LEN[m2 - 1]
        m2 = m2 % 12 + 1
    return d2, m2


# (earlier, later) as Triples, in order.
def two_dates(rng, min_gap=3, max_gap=25):
    m = rng.randrange(1, 13)
    d = rng.randrange(1, _MONTH_LEN[m - 1] - 2)
    d2, m2 = date_after(rng, d, m, min_gap, max_gap)
    return date(d, m), date(d2, m2)


def a_date(rng):
    m = rng.randrange(1, 13)
    d = rng.randrange(1, _MONTH_LEN[m - 1] + 1)
    return date(d, m)


# --------------------------------------------------------------------------
# Small conveniences
# --------------------------------------------------------------------------

def pick(rng, pool):
    return rng.choice(pool)


def person(rng, gender=None):
    return E.full_name(rng, gender)


# A first-person speaker plus the Hindi agreement forms they need.
#
# English has no such agreement, so every g_ slot carries an empty English
# side and the English sentence simply leaves it out.
def gendered(rng):
    g = rng.choice(["m", "f"])
    name = E.full_name(rng, g)
    m = g == "m"

    def a(male, male_rom, female, female_rom):
        return T(male, male_rom, "") if m else T(female, female_rom, "")

    agree = {
        "g_bol": a("बोल रहा हूँ", "bol raha hoon", "बोल रही हूँ", "bol rahi hoon"),
        "g_karunga": a("करूँगा", "karoonga", "करूँगी", "karoongi"),
        "g_paunga": a("पाऊँगा", "paaoonga", "पाऊँगी", "paaoongi"),
        "g_chahta": a("चाहता हूँ", "chaahta hoon", "चाहती हूँ", "chaahti hoon"),
        "g_sakta": a("सकता हूँ", "sakta hoon", "सकती हूँ", "sakti hoon"),
        "g_tha": a("था", "tha", "थी", "thi"),
        "g_gaya": a("गया", "gaya", "गई", "gayi"),
        "g_loonga": a("लूँगा", "loonga", "लूँगी", "loongi"),
        "g_dunga": a("दूँगा", "doonga", "दूँगी", "doongi"),
        "g_raha": a("रहा", "raha", "रही", "rahi"),
        "g_padega": a("पड़ेगा", "padega", "पड़ेगी", "padegi"),
        "g_hua": a("हुआ", "hua", "हुई", "hui"),
        "g_jaunga": a("जाऊँगा", "jaaoonga", "जाऊँगी", "jaaoongi"),
        "g_chuka": a("चुका", "chuka", "चुकी", "chuki"),
        "g_leta": a("लेता", "leta", "लेती", "leti"),
        "g_chukata": a("चुकाता", "chukaata", "चुकाती", "chukaati"),
        "g_lagata": a("लगाता", "lagaata", "लगाती", "lagaati"),
        "g_peeta": a("पीता", "peeta", "पीती", "peeti"),
        "g_pehanta": a("पहनता", "pehanta", "पहनती", "pehanti"),
        "g_bechta": a("बेचता", "bechta", "बेचती", "bechti"),
        "g_nikalta": a("निकलता", "nikalta", "निकलती", "nikalti"),
        "g_lautta": a("लौटता", "lautta", "लौटती", "lautti"),
        "g_janchvata": a("जँचवाता", "janchvaata", "जँचवाती", "janchvaati"),
        "g_rehta": a("रहता", "rehta", "रहती", "rehti"),
        "g_deta": a("देता", "deta", "देती", "deti"),
        "g_bharta": a("भरता", "bharta", "भरती", "bharti"),
        "g_dalta": a("डालता", "daalta", "डालती", "daalti"),
        "g_samajhta": a("समझता", "samajhta", "समझती", "samajhti"),
        "g_manta": a("मानता", "maanta", "मानती", "maanti"),
        "g_pata": a("पाता", "paata", "पाती", "paati"),
        "g_hota": a("होता", "hota", "होती", "hoti"),
        "g_karta": a("करता", "karta", "करती", "karti"),
        "g_jata": a("जाता", "jaata", "जाती", "jaati"),
        "g_padhta": a("पढ़ता", "padhta", "पढ़ती", "padhti"),
        "g_rahunga": a("रहूँगा", "rahoonga", "रहूँगी", "rahoongi"),
        "g_lunga": a("लूँगा", "loonga", "लूँगी", "loongi"),
        "g_milunga": a("मिलूँगा", "miloonga", "मिलूँगी", "miloongi"),
        "g_dunga": a("दूँगा", "doonga", "दूँगी", "doongi"),
    }
    return name, agree, g


# --------------------------------------------------------------------------
# How the speaker opens
# --------------------------------------------------------------------------

# A corpus where every call opens on the same word teaches the model that
# word, not the language.  Each scenario has four pre-written openers; two of
# them begin on a greeting, and the greeting itself is drawn from here, so a
# scenario has sixteen ways of opening on a greeting rather than two.  The
# Hindi and the Hinglish carry the same number of words, because the
# romanisation check compares them word for word.
GREETINGS = [
    T("नमस्ते", "Namaste", "Hello"),
    T("नमस्कार", "Namaskaar", "Hello"),
    T("जी नमस्ते", "Ji namaste", "Hello"),
    T("नमस्ते जी", "Namaste ji", "Hello"),
    T("हाँ जी, नमस्ते", "Haan ji, namaste", "Yes, hello"),
    T("सुनिए", "Suniye", "Excuse me"),
    T("जी सुनिए", "Ji suniye", "Excuse me"),
    T("देखिए", "Dekhiye", "Listen"),
    T("हैलो", "Hello", "Hello"),
    T("राम राम जी", "Ram Ram ji", "Greetings"),
]


# One of the ways a caller opens, drawn for the whole script.
def greeting(rng):
    return rng.choice(GREETINGS)
