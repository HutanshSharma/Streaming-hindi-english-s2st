# Scenario engine: turns a scenario into unique, coherent, length-controlled scripts.
#
# A scenario is a short monologue a single speaker could plausibly say on the
# phone.  Its sentences are written out in advance, in all three forms, so the text
# is meaningful; only the facts inside them (names, amounts, dates, codes) are
# drawn per script, and they are drawn *together*, so the facts in one script
# agree with each other -- a total really is the rate times the quantity, a
# correction really relates to the figure it corrects, and the second date comes
# after the first.
#
# Slots whose name starts with "g_" carry Hindi gender agreement ("बोल रहा हूँ"
# vs "बोल रही हूँ").  English has no such agreement, so those slots are allowed
# to be absent from the English sentence.

import hashlib
import re

import entities
from hindi_num import Triple

# --------------------------------------------------------------------------
# Script structure
# --------------------------------------------------------------------------


# One way of saying one sentence, in all three forms.
class Variant:
    __slots__ = ("hi", "rom", "en")

    def __init__(self, hi, rom, en):
        self.hi, self.rom, self.en = hi, rom, en


def V(hi, rom, en):
    return Variant(hi, rom, en)


# One sentence slot in a scenario, with the ways of saying it.
class Line:
    __slots__ = ("variants", "optional")

    def __init__(self, variants, optional=False):
        self.variants = variants
        self.optional = optional


def L(*variants):
    return Line(list(variants))


# A sentence the generator may drop to land inside the time window.
def OPT(*variants):
    return Line(list(variants), optional=True)


class Scenario:
    def __init__(self, id, title, tags, build, lines):
        self.id = id
        self.title = title
        self.tags = tags
        self._build = build         # rng -> dict of slot name -> Triple
        self.lines = lines

    # The scenario's own facts, plus the ones every scenario shares.
    #
    # `greet` is drawn here rather than in each pack, so that all 432
    # scenarios open in the same sixteen ways without 432 copies of the
    # same list.  It is drawn whether or not the script ends up using it,
    # so one scenario's facts do not depend on which opener was picked.
    def build(self, rng):
        from slots import greeting
        slots = self._build(rng)
        slots.setdefault("greet", greeting(rng))
        return slots


# --------------------------------------------------------------------------
# Duration model
# --------------------------------------------------------------------------

_CONSONANT = re.compile(r"[क-हक़-य़]")
_INDEP_VOWEL = re.compile(r"[अ-औ]")
_VIRAMA = "्"

# Calibrated against ten reference scripts.
SYLLABLES_PER_SECOND = 5.5
PAUSE_PER_SENTENCE = 0.42      # breath and full stop
PAUSE_PER_COMMA = 0.16


# Akshara count of Devanagari text, which tracks spoken syllables closely.
def syllables(hi_text):
    n = 0
    for i, ch in enumerate(hi_text):
        if _INDEP_VOWEL.match(ch):
            n += 1
        elif _CONSONANT.match(ch):
            # a consonant carrying a virama joins the next one: one akshara
            if i + 1 < len(hi_text) and hi_text[i + 1] == _VIRAMA:
                continue
            n += 1
    return n


# Seconds a normal speaker needs to read these sentences aloud.
def estimate_duration(sentences_hi, rate=None):
    rate = rate or SYLLABLES_PER_SECOND
    total_syl = sum(syllables(s) for s in sentences_hi)
    commas = sum(s.count(",") for s in sentences_hi)
    return (total_syl / rate
            + PAUSE_PER_SENTENCE * len(sentences_hi)
            + PAUSE_PER_COMMA * commas)


# --------------------------------------------------------------------------
# Rendering
# --------------------------------------------------------------------------

_SENT_END = ("।", "?", "!")


# Raised when a draw has to be thrown away and tried again.
class Collision(Exception):
    pass


_A_BEFORE_VOWEL = re.compile(r"(?<![A-Za-z])([Aa])(\s+)([A-Za-z]+)")


# Turn "a" into "an" where the following word earns it.
#
# The word after the article is usually a slot value, so the right article is
# not known until the sentence is filled in. Words beginning with u are left
# alone -- "a UPI payment", "a Udaypath Bank account" -- because they are
# said with a y sound, and so is "one".
def _fix_article(en):
    def pick(m):
        art, gap, word = m.group(1), m.group(2), m.group(3)
        if word[0] not in "aeiouAEIOU":
            return m.group(0)
        if word.lower() in ("one", "once"):
            return m.group(0)
        if word[0] in "uU":
            return m.group(0)
        return art + "n" + gap + word

    return _A_BEFORE_VOWEL.sub(pick, en)


# Capitalise the first Latin letter, for sentences that open on a number word.
def _cap(text):
    for i, ch in enumerate(text):
        if ch.isalpha():
            return text[:i] + ch.upper() + text[i + 1:]
    return text


# True if one run of words is read out three times or more.
#
# A speaker may well repeat an account number once; saying it a third time
# inside forty seconds means the facts were stacked badly, not that someone
# really spoke that way.
def _says_same_thing_thrice(hi_text):
    words = hi_text.replace(",", " ").split()
    counts = {}
    for i in range(len(words) - 4):
        run = " ".join(words[i:i + 5])
        counts[run] = counts.get(run, 0) + 1
        if counts[run] >= 3:
            return True
    return False


# Split the slot Triples into one plain-string dict per language.
def _contexts(slots):
    hi, rom, en = {}, {}, {}
    for k, v in slots.items():
        if isinstance(v, Triple):
            hi[k], rom[k], en[k] = v.hi, v.rom, v.en
        else:                                  # a plain string used in all three
            hi[k] = rom[k] = en[k] = str(v)
    return hi, rom, en


# Build one script, or raise Collision if the draw has to be redone.
#
# seen_sentences is a Counter of Hindi sentences already used anywhere in the
# corpus.  A sentence with facts in it is unique by construction; a plain
# connective sentence may recur, but never more than max_repeat times, which
# keeps the corpus from leaning on a handful of stock phrases.
def render_script(scenario, rng, seen_sentences, seen_scripts,
                  target=(42.0, 53.0), max_repeat=20):
    entities.start_script()
    slots = scenario.build(rng)
    ctx_hi, ctx_rom, ctx_en = _contexts(slots)

    chosen = []
    for li, line in enumerate(scenario.lines):
        vi = rng.randrange(len(line.variants))
        chosen.append((line, line.variants[vi], li, vi))

    def render(pairs):
        return [(var.hi.format(**ctx_hi),
                 _cap(var.rom.format(**ctx_rom)),
                 _fix_article(_cap(var.en.format(**ctx_en)))) for _, var, _, _ in pairs]

    lo, hi_lim = target
    kept = list(chosen)
    while True:
        sents = render(kept)
        if estimate_duration([s[0] for s in sents]) <= hi_lim:
            break
        droppable = [p for p in kept if p[0].optional]
        if not droppable:
            break
        kept.remove(rng.choice(droppable))

    # Dropping optional sentences beyond what the clock requires was tried and
    # made things worse: shorter scripts have fewer possible shapes, so both the
    # number of distinct sentence plans and the amount of text went down.
    sents = render(kept)
    dur = estimate_duration([s[0] for s in sents])
    if not (lo <= dur <= hi_lim):
        raise Collision(f"duration {dur:.1f}s outside {lo}-{hi_lim}s")

    # A sentence that would repeat is dropped if the speaker could have left it
    # out anyway; if it is one of the sentences the script needs, the whole draw
    # is thrown away and tried again.
    while True:
        sents = render(kept)
        clash = None
        for (line, _, _, _), rendered in zip(kept, sents):
            if seen_sentences.get(rendered[0], 0) >= max_repeat:
                if not line.optional:
                    raise Collision("required sentence would repeat")
                clash = kept[[k[0] for k in kept].index(line)]
                break
        if clash is None:
            break
        kept.remove(clash)

    dur = estimate_duration([s[0] for s in sents])
    if not (lo <= dur <= hi_lim):
        raise Collision(f"duration {dur:.1f}s outside {lo}-{hi_lim}s after drops")

    hi_sents = [s[0] for s in sents]
    if _says_same_thing_thrice(" ".join(hi_sents)):
        raise Collision("same fact read out three times")

    key = "\n".join(hi_sents)
    if key in seen_scripts:
        raise Collision("identical script")

    # How this script opens, as the phrasing rather than the words: which of
    # the scenario's openers was used, and which greeting it drew if that
    # opener greets at all.  Two scripts that open on the same sentence with
    # different names in it count as the same opening, which is the point --
    # the facts already differ everywhere, the phrasing is what repeats.
    opener = next((v for _, v, li, _ in kept if li == 0), None)
    opener_vi = next((vi for _, _, li, vi in kept if li == 0), 0)
    greeted = opener is not None and "{greet}" in opener.hi
    opening = f"{opener_vi}|{slots['greet'].hi if greeted else ''}"

    return {
        "scenario": scenario.id,
        "title": scenario.title,
        "tags": scenario.tags,
        "est_duration_sec": round(dur, 2),
        "n_sentences": len(sents),
        "shape": [[li, vi] for _, _, li, vi in kept],
        "opening": opening,
        "sentences": [{"hi": a, "rom": b, "en": c} for a, b, c in sents],
    }, key, hi_sents


# Static checks, run before any script is generated.
#
# Returns (errors, warnings).
def check_scenario(scenario):
    errors, warnings = [], []
    for i, line in enumerate(scenario.lines):
        for j, var in enumerate(line.variants):
            where = f"{scenario.id} line {i} variant {j}"
            hi = var.hi.rstrip()
            if not hi.endswith(_SENT_END):
                errors.append(f"{where}: Hindi does not end in । ? !")
            # slot names may contain digits ({d1}); the spoken text may not
            bare_hi = re.sub(r"\{\w+\}", "", var.hi)
            bare_rom = re.sub(r"\{\w+\}", "", var.rom)
            if re.search(r"[0-9]", bare_hi):
                errors.append(f"{where}: Hindi contains digits")
            if re.search(r"[0-9]", bare_rom):
                errors.append(f"{where}: Hinglish contains digits")
            hi_slots = set(re.findall(r"\{(\w+)\}", var.hi))
            rom_slots = set(re.findall(r"\{(\w+)\}", var.rom))
            en_slots = set(re.findall(r"\{(\w+)\}", var.en))
            if hi_slots != rom_slots:
                errors.append(f"{where}: Hindi/Hinglish slot mismatch "
                              f"{sorted(hi_slots ^ rom_slots)}")
            # English carries no gender agreement, so g_ slots may be dropped
            hi_content = {s for s in hi_slots if not s.startswith("g_")}
            en_content = {s for s in en_slots if not s.startswith("g_")}
            if hi_content != en_content:
                errors.append(f"{where}: Hindi/English slot mismatch "
                              f"{sorted(hi_content ^ en_content)}")
            if not hi_content:
                warnings.append(f"{where}: no facts in this sentence, so it "
                                f"will recur across scripts")
            # The speaker is a woman in half the corpus, so a first-person
            # verb of theirs cannot be written masculine: "देता हूँ" has to be
            # a slot. The lookbehind lets "{g_karta} हूँ" through, which is
            # the slot doing exactly that.
            stuck = re.search(r"(?<!\})\s([ऀ-ॿ]+ता)\s+हूँ", var.hi)
            if stuck:
                errors.append(f"{where}: \"{stuck.group(1)} हूँ\" is fixed "
                              f"masculine; a woman reading this says "
                              f"\"{stuck.group(1)[:-1]}ी हूँ\"")
            # These slots already carry their auxiliary, so a हूँ after one
            # of them is a second one: "सकती हूँ हूँ".
            twice = re.search(r"\{(g_sakta|g_chahta|g_bol)\}\s+(हूँ|hoon)",
                              var.hi + " " + var.rom)
            if twice:
                errors.append(f"{where}: {{{twice.group(1)}}} already ends in "
                              f"हूँ, so the one after it is a second")
    return errors, warnings


# Deterministic per-script seed, so a rerun reproduces the corpus exactly.
def script_seed(scenario_id, index, attempt=0):
    h = hashlib.sha256(
        f"{scenario_id}/{index}/{attempt}".encode("utf-8")).hexdigest()
    return int(h[:16], 16)
