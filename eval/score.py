"""Score one model run against the dataset's reference English.

Reads a run folder (outputs.jsonl from run_model.py, asr.jsonl from
transcribe_outputs.py) and the manifest rows of the same records, and reports:

  * translation quality: BLEU on the recognised speech and on the model's own text stream,
    with numbers brought to one form first ("25,000", "25k" and "twenty-five thousand" are equal)
    and short forms written out ("don't" and "do not" are equal), because the recogniser writes
    either form for the same speech;
  * entity accuracy by kind: names, acronyms, long digit strings (phone, account, ID numbers),
    amounts (lakh, crore, rupees, percent), other numbers, and month or weekday names;
  * intent signals: negations kept, questions kept, corrected values kept after a self-correction.
    Questions are counted by question marks. For some clips the recogniser writes no punctuation
    at all; those clips are left out of the question count, and their number is reported;
  * lag: when the English starts and ends against the Hindi.

Every score comes with a 95 % range from resampling the records. These are estimates for
comparing our own versions; they are not the organisers' scores.

Output, in the run folder:
    scores.json          all numbers
    entity_errors.csv    every reference entity that was not found, for the error analysis

usage:
    python score.py --run runs/base_val --manifest validation_manifest.jsonl
    python score.py --run runs/ft_A_val --manifest validation_manifest.jsonl --compare runs/base_val/scores.json
    python score.py --self-test
"""
import argparse
import collections
import csv
import json
import math
import os
import random
import re
import statistics
import sys

UNITS = dict(zip("zero one two three four five six seven eight nine".split(), range(10)))
TEENS = dict(zip("ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(), range(10, 20)))
TENS = dict(zip("twenty thirty forty fifty sixty seventy eighty ninety".split(), range(20, 100, 10)))
SCALES = {"thousand": 1e3, "lakh": 1e5, "lakhs": 1e5, "lac": 1e5, "lacs": 1e5, "crore": 1e7, "crores": 1e7,
          "million": 1e6, "billion": 1e9}
ORDINALS = {"third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
            "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14, "fifteenth": 15, "sixteenth": 16,
            "seventeenth": 17, "eighteenth": 18, "nineteenth": 19, "twentieth": 20, "thirtieth": 30}
ORDINALS_AFTER_TENS = {"first": 1, "second": 2, **{k: v for k, v in ORDINALS.items() if v < 10}}
MONEY_WORDS = {"rupee", "rupees", "rs", "paise", "paisa", "percent"}
MONTHS = "january february march april may june july august september october november december".split()
WEEKDAYS = "monday tuesday wednesday thursday friday saturday sunday".split()
NAME_STOP = {"i", "i'm", "i'll", "i've", "i'd", "sir", "madam", "ma'am", "mr", "mrs", "ms", "dr", "ok", "okay",
             "yes", "no", "hello", "hi", "oh", "god", "please", "thank", "thanks"}
NEGATIONS = {"not", "no", "never", "neither", "nor", "cannot", "without", "nothing", "nobody", "none"}
# short forms the recogniser may write either way; both sides are brought to the long form before comparing
SHORT_FORMS = {"won't": "will not", "can't": "can not", "cannot": "can not", "shan't": "shall not", "i'm": "i am",
               "let's": "let us", **{w + "'s": w + " is" for w in ("it", "that", "there", "here", "he", "she", "what",
                                                                  "where", "who", "how")}}
SHORT_ENDINGS = (("n't", "not"), ("'ll", "will"), ("'re", "are"), ("'ve", "have"))
CORRECTION = re.compile(r"\bsorry\b|\bi mean\b|, no,|\brather\b|\bcorrection\b", re.I)

LEX = re.compile(r"\d[\d,]*(?:\.\d+)?(?:k|st|nd|rd|th)?(?![a-z])|[a-z]+(?:'[a-z]+)?|[,;:.!?]")
Tok = collections.namedtuple("Tok", "kind text value")


def lex(text):
    """Split text into typed tokens: d digits, u/t/x number words, h hundred, s scale, o ordinal, w word, p punctuation."""
    t = text.lower().replace("₹", " rupees ").replace("%", " percent ")
    t = re.sub(r"[-‐-―/]", " ", t).replace("’", "'")
    out = []
    for m in LEX.finditer(t):
        s = m.group(0)
        if s[0].isdigit():
            body = re.match(r"[\d,]*(?:\.\d+)?", s).group(0).rstrip(",")
            digits = body.replace(",", "")
            value = float(digits) * (1000 if s.endswith("k") else 1)
            plain = "." not in digits and not s.endswith("k")
            out.append(Tok("d", digits if plain else "", value))
            if m.group(0).rstrip("kstndrh").endswith(","):
                out.append(Tok("p", ",", None))
        elif s in UNITS:
            out.append(Tok("u", s, UNITS[s]))
        elif s in TEENS:
            out.append(Tok("t", s, TEENS[s]))
        elif s in TENS:
            out.append(Tok("x", s, TENS[s]))
        elif s in ("hundred", "hundreds"):
            out.append(Tok("h", s, 100))
        elif s in SCALES:
            out.append(Tok("s", s, SCALES[s]))
        elif s in ORDINALS:
            out.append(Tok("o", s, ORDINALS[s]))
        elif s in ",;:.!?":
            out.append(Tok("p", s, None))
        else:
            out.append(Tok("w", s, None))
    return out


def written_out(word):
    """A short form as its full words: "don't" -> ["do", "not"]. Other words come back unchanged."""
    if word in SHORT_FORMS:
        return SHORT_FORMS[word].split()
    for ending, full in SHORT_ENDINGS:
        if word.endswith(ending) and len(word) > len(ending):
            return [word[:-len(ending)], full]
    return [word]


def fmt(value):
    return str(int(round(value))) if abs(value - round(value)) < 1e-9 else ("%.4f" % value).rstrip("0")


def parse_cardinal(T, i):
    """Read one number starting at T[i]. Returns (value, next index, scale word used, token kinds) or None."""
    total = cur = 0.0
    seen = False
    last = scale = None
    kinds = []
    j = i
    n = len(T)
    if T[j].text == "a" and j + 1 < n and T[j + 1].kind in "hs":
        cur, seen, last, j = 1.0, True, "a", j + 1
    while j < n:
        t = T[j]
        if t.kind == "d":
            if last in ("u", "t", "x", "d", "o", "a"):
                break
            cur, last = cur + t.value, "d"
        elif t.kind == "u":
            if last in ("u", "t", "d", "o", "a"):
                break
            cur, last = cur + t.value, "u"
        elif t.kind == "t":
            if last in ("u", "t", "x", "d", "o", "a"):
                break
            cur, last = cur + t.value, "t"
        elif t.kind == "x":
            if last in ("u", "t", "x", "d", "o", "a"):
                break
            cur, last = cur + t.value, "x"
        elif t.kind == "o" or (last == "x" and t.text in ORDINALS_AFTER_TENS):
            if last in ("u", "t", "d", "o", "a"):
                break
            cur += t.value if t.kind == "o" else ORDINALS_AFTER_TENS[t.text]
            kinds.append("o")
            seen, j = True, j + 1
            break
        elif t.kind == "h":
            if not seen:
                return None
            cur, last = (cur or 1.0) * 100, "h"
        elif t.kind == "s":
            if not seen:
                return None
            total, cur, last, scale = total + (cur or 1.0) * t.value, 0.0, "s", t.text
        elif t.text == "and" and seen:
            if j + 3 < n and T[j + 1].text == "a" and T[j + 2].text == "half" and T[j + 3].kind in "hs":
                cur, j = cur + 0.5, j + 3
                continue
            if last in ("h", "s") and j + 1 < n and T[j + 1].kind in "utxd":
                j += 1
                continue
            break
        else:
            break
        kinds.append(t.kind)
        seen = True
        j += 1
    if not seen:
        return None
    return total + cur, j, scale, kinds


def read_digit_string(T, i):
    """A run of spoken or written digits, across commas: 'nine nine zero, five three nine' or '990, 539'."""
    pieces = []
    j = i
    n = len(T)
    while j < n:
        t = T[j]
        if t.kind == "u":
            pieces.append(str(t.value))
        elif t.kind == "d" and t.text:
            pieces.append(t.text)
        elif t.text in ("double", "triple") and j + 1 < n and T[j + 1].kind == "u":
            pieces.extend([str(T[j + 1].value)] * (2 if t.text == "double" else 3))
            j += 1
        elif t.kind == "p" and t.text == "," and pieces and j + 1 < n and (
                T[j + 1].kind == "u" or (T[j + 1].kind == "d" and T[j + 1].text) or T[j + 1].text in ("double", "triple")):
            j += 1
            continue
        else:
            break
        j += 1
    if j < n and T[j].kind in "hs":      # "two thousand": a number, not a digit string
        return None
    if len(pieces) < 2:
        return None
    joined = "".join(pieces)
    if all(len(p) == 1 for p in pieces):
        return (joined, j) if len(pieces) >= 3 else None
    return (joined, j) if len(joined) >= 7 else None


def analyse(text):
    """Return (bleu tokens, entities, negation count). Entities are (kind, value)."""
    T = lex(text)
    words, entities = [], []
    neg = 0
    i = 0
    n = len(T)
    while i < n:
        t = T[i]
        starts_number = t.kind in "dutxo" or (t.text == "a" and i + 1 < n and T[i + 1].kind in "hs") or (
            t.text in ("double", "triple") and i + 1 < n and T[i + 1].kind == "u")
        if starts_number:
            ds = read_digit_string(T, i)
            if ds:
                value, i = ds
                entities.append(("digit string" if len(value) >= 5 else "number", value))
                words.append(value)
                continue
            got = parse_cardinal(T, i)
            if got:
                value, j, scale, kinds = got
                # a year said as two numbers: "nineteen ninety nine", "twenty twenty four"
                if value in (18, 19, 20) and kinds in (["t"], ["x"]) and j < n and T[j].kind in "tx":
                    nxt = parse_cardinal(T, j)
                    if nxt and nxt[0] < 100 and nxt[2] is None:
                        value, j = value * 100 + nxt[0], nxt[1]
                if kinds == ["u"] and t.text == "one":      # "no one", "this one": not counted as a number
                    words.append("one")
                    i += 1
                    continue
                money = scale in ("lakh", "lakhs", "lac", "lacs", "crore", "crores") or (
                    j < n and T[j].text in MONEY_WORDS) or (i > 0 and T[i - 1].text in MONEY_WORDS)
                entities.append(("amount" if money else "number", fmt(value)))
                words.append(fmt(value))
                i = j
                continue
        if t.kind == "p":
            i += 1
            continue
        if t.text in NEGATIONS or t.text.endswith("n't"):
            neg += 1
        words += written_out(t.text)
        i += 1
    return words, entities, neg


def merge_letters(tokens):
    """Join spelled-out letters: ['w', 'k'] becomes ['wk']."""
    out = []
    for w in tokens:
        if len(w) == 1 and w.isalpha() and out and out[-1][1]:
            out[-1] = (out[-1][0] + w, True)
        else:
            out.append((w, len(w) == 1 and w.isalpha()))
    return [w for w, _ in out]


def reference_names(sentence):
    """Capitalised words that are not the first word of the sentence: names and acronyms."""
    found = []
    text = sentence.replace("’", "'")
    raw = [(m.group(0), text[:m.start()].rstrip()[-1:]) for m in re.finditer(r"[A-Za-z][A-Za-z']*", text)]
    run = ""
    for k, (w, before) in enumerate(raw + [("", "")]):
        if len(w) == 1 and w.isupper() and w != "I":
            run += w
            continue
        if len(run) >= 2:
            found.append(("acronym", run.lower()))
        run = ""
        # the first word of a sentence or clause is capitalised whatever it is
        if k == 0 or not w or not w[0].isupper() or before in tuple(".?!;:\"“("):
            continue
        low = w.lower().removesuffix("'s")
        if low in NAME_STOP or low in UNITS or low in TEENS or low in TENS or low in SCALES or low in ORDINALS:
            continue
        if low in MONTHS or low in WEEKDAYS:
            found.append(("month or weekday", low))
        elif w.isupper() and len(w) >= 2:
            found.append(("acronym", low))
        elif len(low) >= 3:
            found.append(("name", low))
    return found


def edit_distance(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def name_found(name, hyp_words, lenient):
    if name in hyp_words:
        return True
    if not lenient or len(name) < 4:
        return False
    limit = 1 if len(name) <= 6 else 2
    return any(abs(len(w) - len(name)) <= limit and edit_distance(name, w) <= limit for w in hyp_words)


def ngram_stats(hyp, ref):
    stats = [len(hyp), len(ref)]
    for n in range(1, 5):
        h = collections.Counter(tuple(hyp[i:i + n]) for i in range(len(hyp) - n + 1))
        r = collections.Counter(tuple(ref[i:i + n]) for i in range(len(ref) - n + 1))
        stats += [sum(min(c, r[g]) for g, c in h.items()), max(0, len(hyp) - n + 1)]
    return stats


def bleu_from(stats):
    hl, rl = stats[0], stats[1]
    if hl == 0 or min(stats[2::2]) == 0:
        return 0.0
    bp = 1.0 if hl > rl else math.exp(1 - rl / hl)
    return 100 * bp * math.exp(sum(math.log(stats[2 + 2 * i] / stats[3 + 2 * i]) for i in range(4)) / 4)


def origin(rec):
    src = rec["source"]
    corpus = (src[0] if isinstance(src, list) else src)["corpus"]
    return "team" if corpus.startswith("team") else ("indicvoices" if corpus.startswith("IndicVoices") else "hiacc")


def score_record(rec, hyp_text, hyp_words_timed):
    """Everything measured on one record for one hypothesis text."""
    ref_sentences = [s["en_text"] for s in rec["sentences"]]
    ref_words, ref_ents, ref_neg = analyse(" ".join(ref_sentences))
    hyp_words, hyp_ents, hyp_neg = analyse(hyp_text)
    out = {"bleu": ngram_stats(hyp_words, ref_words)}
    masked = lambda ws, ents: ["<num>" if w in {v for _, v in ents} else w for w in ws]
    out["bleu_masked"] = ngram_stats(masked(hyp_words, hyp_ents), masked(ref_words, ref_ents))

    counts = collections.defaultdict(lambda: [0, 0])     # kind -> [found, total]
    missed = []
    pool = collections.Counter(v for _, v in hyp_ents)
    hyp_values_in_order = [v for _, v in hyp_ents]
    # a long number that the output split into neighbouring groups ("6754. 3760") still counts
    split_forms = {"".join(hyp_values_in_order[i:i + k])
                   for k in (2, 3, 4) for i in range(len(hyp_values_in_order) - k + 1)}
    for kind, value in ref_ents:
        counts[kind][1] += 1
        if pool[value] > 0:
            pool[value] -= 1
            counts[kind][0] += 1
        elif kind == "digit string" and value in split_forms:
            counts[kind][0] += 1
        else:
            missed.append((kind, value))
    hyp_set = set(merge_letters([w for w in hyp_words]))
    for sentence in ref_sentences:
        for kind, value in reference_names(sentence):
            ok = name_found(value, hyp_set, lenient=(kind == "name"))
            counts[kind][1] += 1
            counts[kind][0] += ok
            if kind == "name":
                counts["name, exact spelling"][1] += 1
                counts["name, exact spelling"][0] += value in hyp_set
            if not ok:
                missed.append((kind, value))

    counts["negations kept"][1] += ref_neg
    counts["negations kept"][0] += min(ref_neg, hyp_neg)
    out["extra_negations"] = max(0, hyp_neg - ref_neg)
    # a transcript with no punctuation at all cannot show a question: leave the clip out of that count
    out["unpunctuated"] = len(hyp_words) > 8 and not re.search(r"[.,;:!?]", hyp_text)
    if not out["unpunctuated"]:
        ref_q = sum(1 for s in ref_sentences if s.rstrip().endswith("?"))
        counts["questions kept"][1] += ref_q
        counts["questions kept"][0] += min(ref_q, hyp_text.count("?"))

    # self-correction: the first number or name after the correction word must be in the output
    hyp_values = {v for _, v in hyp_ents}
    for sentence in ref_sentences:
        m = CORRECTION.search(sentence)
        if not m:
            continue
        _, after, _ = analyse(sentence[m.end():])
        names = [v for k, v in reference_names("x " + sentence[m.end():]) if k == "name"]
        target = after[0][1] if after else (names[0] if names else None)
        if target is None:
            continue
        ok = target in hyp_values or name_found(target, hyp_set, True)
        counts["corrected value kept"][1] += 1
        counts["corrected value kept"][0] += ok
        if not ok:
            missed.append(("corrected value", target))

    out["entities"] = {k: v for k, v in counts.items()}
    out["missed"] = missed

    # lag, when word times are available
    if hyp_words_timed:
        S = rec["sentences"]
        hw = rec["hi_words"]
        start, end = S[0]["hi_start"], S[-1]["hi_end"]
        d = [w["start"] for w in hyp_words_timed]
        m = len(d)
        out["lag"] = {
            "first_word_after_hindi_starts": d[0] - start,
            "last_word_after_hindi_ends": hyp_words_timed[-1]["end"] - end,
            "average_lag": statistics.mean(d[k] - hw[min(len(hw) - 1, int(k / m * len(hw)))]["start"] for k in range(m)),
        }
        nref = len(" ".join(ref_sentences).split())
        gamma = (end - start) / max(m, nref)
        rel = [x - start for x in d]
        nmax = next((k + 1 for k, x in enumerate(rel) if x >= end - start), m)
        out["lag"]["laal"] = sum(rel[k] - k * gamma for k in range(nmax)) / nmax
    return out


def summarise(per_record, rng, rounds):
    """Totals with a 95 % range from resampling the records."""
    def total(sample):
        res = {}
        for key in ("bleu", "bleu_masked"):
            res[key] = bleu_from([sum(r[key][i] for r in sample) for i in range(10)])
        kinds = sorted({k for r in sample for k in r["entities"]})
        for k in kinds:
            f = sum(r["entities"].get(k, [0, 0])[0] for r in sample)
            t = sum(r["entities"].get(k, [0, 0])[1] for r in sample)
            res["entity:" + k] = 100 * f / t if t else None
        lag = [r["lag"] for r in sample if "lag" in r]
        for k in (lag[0] if lag else {}):
            res["lag:" + k] = statistics.median(x[k] for x in lag)
        return res

    point = total(per_record)
    draws = collections.defaultdict(list)
    for _ in range(rounds):
        sample = [per_record[rng.randrange(len(per_record))] for _ in per_record]
        for k, v in total(sample).items():
            if v is not None:
                draws[k].append(v)
    out = {}
    for k, v in point.items():
        if v is None:
            continue
        d = sorted(draws[k])
        entry = {"value": round(v, 2)}
        if d:
            entry["low"], entry["high"] = round(d[int(0.025 * (len(d) - 1))], 2), round(d[int(0.975 * (len(d) - 1))], 2)
        if k.startswith("entity:"):
            entry["count"] = sum(r["entities"].get(k[7:], [0, 0])[1] for r in per_record)
        out[k] = entry
    out["extra_negations"] = sum(r["extra_negations"] for r in per_record)
    out["unpunctuated_clips"] = sum(1 for r in per_record if r.get("unpunctuated"))
    return out


def self_test():
    def ents(text):
        return analyse(text)[1]
    cases = [
        ("two thousand five hundred", [("number", "2500")]),
        ("2,500", [("number", "2500")]),
        ("fifteen hundred rupees", [("amount", "1500")]),
        ("one hundred fifty", [("number", "150")]),
        ("one hundred and fifty", [("number", "150")]),
        ("one lakh twenty-four thousand rupees", [("amount", "124000")]),
        ("1,24,000 rupees", [("amount", "124000")]),
        ("one and a half lakh", [("amount", "150000")]),
        ("three and a half crore", [("amount", "35000000")]),
        ("2.5 lakh", [("amount", "250000")]),
        ("25k", [("number", "25000")]),
        ("twenty-five thousand", [("number", "25000")]),
        ("₹1", [("amount", "1")]),
        ("nine nine one one zero three nine two six five six", [("digit string", "99110392656")]),
        ("99110392656", [("number", "99110392656")]),
        ("nine nine zero, five three nine, two three two zero", [("digit string", "9905392320")]),
        ("990, 539, 2320", [("digit string", "9905392320")]),
        ("five four nine, two three zero three", [("digit string", "5492303")]),
        ("the sixteenth of December, two thousand one", [("number", "16"), ("number", "2001")]),
        ("16th December 2001", [("number", "16"), ("number", "2001")]),
        ("the twenty-second of July, two thousand eleven", [("number", "22"), ("number", "2011")]),
        ("nineteen ninety nine", [("number", "1999")]),
        ("twenty twenty four", [("number", "2024")]),
        ("three or four days", [("number", "3"), ("number", "4")]),
        ("no one came, not this one", []),
        ("half past ten", [("number", "10")]),
        ("thousands of people", []),
        ("a hundred rupees", [("amount", "100")]),
        ("double five six seven", [("number", "5567")]),
        ("MG2714340", [("number", "2714340")]),
        ("in 2019, 5 people", [("number", "2019"), ("number", "5")]),
        ("seven percent", [("amount", "7")]),
    ]
    bad = 0
    for text, want in cases:
        got = ents(text)
        want_values = [v for _, v in want]
        if [v for _, v in got] != want_values:
            bad += 1
            print("FAIL", repr(text), "->", got, "expected", want)
    # equal numbers in different forms must match as entities
    a = score_record({"sentences": [{"en_text": "Send twenty-five thousand rupees to Praveen Rana on the sixteenth of December.",
                                     "hi_start": 0, "hi_end": 4}], "hi_words": [{"start": 0.0}]},
                     "Send 25,000 rupees to Pravin Rana on 16th December.", None)
    e = a["entities"]
    checks = [e["amount"] == [1, 1], e["number"] == [1, 1], e["name"] == [2, 2], e["name, exact spelling"] == [1, 2],
              e["month or weekday"] == [1, 1], reference_names("Tell W K and UPI to Lokesh") == [("acronym", "wk"), ("acronym", "upi"), ("name", "lokesh")],
              analyse("I don't know, never")[2] == 2,
              analyse("I don't know, we'll go, there's time")[0] == analyse("I do not know, we will go, there is time")[0],
              analyse("He can't come, it won't work")[0] == analyse("He cannot come, it will not work")[0],
              analyse("He can't come, it won't work")[2] == analyse("He cannot come, it will not work")[2] == 2,
              analyse("Ram's house")[0] == ["ram's", "house"]]
    q = {"sentences": [{"en_text": "Where will you go tomorrow morning with all of them?", "hi_start": 0, "hi_end": 4}],
         "hi_words": [{"start": 0.0}]}
    checks += [score_record(q, "Where will you go tomorrow morning with all of them?", None)["entities"]["questions kept"] == [1, 1],
               score_record(q, "Where will you go tomorrow morning with all of them.", None)["entities"]["questions kept"] == [0, 1],
               "questions kept" not in score_record(q, "where will you go tomorrow morning with all of them", None)["entities"],
               score_record(q, "where will you go tomorrow morning with all of them", None)["unpunctuated"] is True]
    bad += sum(1 for c in checks if not c)
    if not all(checks):
        print("FAIL record checks", checks, dict(e))
    print("self-test:", "passed" if bad == 0 else f"{bad} failures", f"({len(cases) + len(checks)} checks)")
    return bad == 0


def show(scores, baseline=None):
    labels = [("bleu", "BLEU (numbers in one form)"), ("bleu_masked", "BLEU (numbers masked)")]
    for name, block in scores.items():
        if not isinstance(block, dict) or "bleu" not in block:
            continue
        print(f"\n== {name}")
        keys = [k for k, _ in labels] + sorted(k for k in block if k.startswith("entity:")) + sorted(k for k in block if k.startswith("lag:"))
        for k in keys:
            if k not in block:
                continue
            e = block[k]
            label = dict(labels).get(k, k.split(":", 1)[-1].replace("_", " "))
            unit = " s" if k.startswith("lag:") else ("%" if k.startswith("entity:") else "")
            line = f"  {label:<38}{e['value']:>8.2f}{unit:<2} [{e.get('low', float('nan')):.2f} to {e.get('high', float('nan')):.2f}]"
            if "count" in e:
                line += f"  n={e['count']}"
            if baseline and name in baseline and k in baseline[name]:
                line += f"   change {e['value'] - baseline[name][k]['value']:+.2f}"
            print(line)
        print(f"  negations added that the reference does not have: {block['extra_negations']}")
        if block.get("unpunctuated_clips"):
            print(f"  clips written without any punctuation, left out of 'questions kept': {block['unpunctuated_clips']}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--run", help="run folder with outputs.jsonl and asr.jsonl")
    p.add_argument("--manifest", help="manifest rows of the records in the run")
    p.add_argument("--compare", help="scores.json of another run, to print the change against it")
    p.add_argument("--rounds", type=int, default=1000, help="resampling rounds for the 95 %% range")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()
    if a.self_test:
        sys.exit(0 if self_test() else 1)
    if not a.run or not a.manifest:
        p.error("--run and --manifest are required")

    def load(path):
        with open(path, encoding="utf-8") as f:
            return {r["id"]: r for r in map(json.loads, filter(str.strip, f))}
    outputs = load(os.path.join(a.run, "outputs.jsonl"))
    asr_path = os.path.join(a.run, "asr.jsonl")
    asr = load(asr_path) if os.path.exists(asr_path) else {}
    manifest = {i: r for i, r in load(a.manifest).items() if i in outputs}
    if len(manifest) != len(outputs):
        raise SystemExit(f"{len(outputs) - len(manifest)} records of the run are not in the manifest")
    if asr and set(asr) != set(outputs):
        raise SystemExit("asr.jsonl does not cover the same records as outputs.jsonl")

    scores = {"records": len(outputs), "run": os.path.basename(os.path.normpath(a.run))}
    errors = []
    views = [("speech", lambda i: (asr[i]["asr_text"], asr[i]["words"]))] if asr else []
    views.append(("text stream", lambda i: (outputs[i]["text"], [{"start": w["t"], "end": w["t"]} for w in outputs[i]["words"]])))
    for view, get in views:
        per = {}
        for i, rec in manifest.items():
            text, timed = get(i)
            per[i] = score_record(rec, text, timed)
            if view == views[0][0]:
                errors += [(i, origin(rec), kind, value) for kind, value in per[i]["missed"]]
        rng = random.Random(a.seed)
        scores[view] = summarise(list(per.values()), rng, a.rounds)
        if view == views[0][0]:
            for g in ("team", "indicvoices", "hiacc"):
                rows = [per[i] for i, r in manifest.items() if origin(r) == g]
                if rows:
                    scores[f"{view}, {g} ({len(rows)} records)"] = summarise(rows, random.Random(a.seed), max(100, a.rounds // 5))
    scores["ended_by_model"] = sum(1 for o in outputs.values() if o.get("ended_by_model"))

    with open(os.path.join(a.run, "scores.json"), "w", encoding="utf-8") as f:
        json.dump(scores, f, indent=1)
    with open(os.path.join(a.run, "entity_errors.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["record_id", "source", "kind", "reference_value_not_found"])
        w.writerows(sorted(errors))
    baseline = json.load(open(a.compare, encoding="utf-8")) if a.compare else None
    print(f"{scores['records']} records, {scores['ended_by_model']} ended by the model's own end token")
    show(scores, baseline)
    print(f"\nwritten: {os.path.join(a.run, 'scores.json')} and entity_errors.csv ({len(errors)} entities not found)")


if __name__ == "__main__":
    main()
