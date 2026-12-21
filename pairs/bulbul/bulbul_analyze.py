"""The figures behind the Bulbul pace and temperature choice, from the saved test results.

    python bulbul_analyze.py

Reads what bulbul_test.py and bulbul_temp_test.py saved (data/bulbul_test/pace_*/results.csv and
data/bulbul_temp_test/p<pace>_t<temperature>/*.json) and prints two tables. No API call, no key.

Pace test: speaking rate at each pace.
Temperature test, per pace and temperature (20 lines x 2 takes each):
    wrong words    words of the text that Sarvam speech-to-text heard differently (word edit distance, after
                   lower-casing, dropping punctuation and writing short forms out), of all words
    number words   number words of the text missing from the transcript
    take diff      |take 1 - take 2| / their mean length, averaged over the lines: how steady the length is
    seconds        median clip length
"""
import collections
import csv
import glob
import json
import re
import statistics
import sys

NUMBER = re.compile(r"\b(one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|"
                    r"sixty|seventy|eighty|ninety|hundred|thousand|lakh|crore|percent)\b", re.I)


SHORT = (("n't", " not"), ("'ll", " will"), ("'ve", " have"), ("'re", " are"), ("'m", " am"), ("'d", " would"),
         ("'s", " is"))
SPELLING = {"colour": "color"}


def words(text):
    """Lower case, no punctuation, and the differences that are only writing made equal on both sides: short
    forms written out (he'll = he will), British and American spelling, a spelled-out code (U H I D = UHID)."""
    text = text.lower().replace("’", "'").replace("-", " ")
    for short, full in SHORT:
        text = text.replace(short, full)
    out = []
    run = []
    for w in re.sub(r"[^a-z0-9 ]+", " ", text).split() + [""]:
        if len(w) == 1 and w.isalpha():
            run.append(w)
            continue
        out += ["".join(run)] if len(run) >= 3 else run
        run = []
        if w:
            out.append(SPELLING.get(w, w))
    return out


def edits(a, b):
    """Word edit distance from the text a to the transcript b."""
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def pace_test():
    print("Pace test (10 lines, temperature 0.6)")
    print(f"{'pace':>5} {'words/s':>8} {'chars/s':>8} {'English / Hindi length':>23}")
    for path in sorted(glob.glob("data/bulbul_test/pace_*/results.csv")):
        rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
        en = sum(float(r["english_seconds"]) for r in rows)
        hi = sum(float(r["hindi_seconds"]) for r in rows)
        pace = path.replace("\\", "/").split("pace_")[1].split("/")[0]
        print(f"{pace:>5} {sum(int(r['words']) for r in rows) / en:8.2f} {sum(len(r['text']) for r in rows) / en:8.1f} {en / hi:23.2f}")


def temperature_test():
    cells = collections.defaultdict(list)
    for path in glob.glob("data/bulbul_temp_test/*/*.json"):
        r = json.load(open(path, encoding="utf-8"))
        cells[(r["pace"], r["temperature"])].append(r)
    total = [0, 0, 0, 0]
    print(f"\nTemperature test ({sum(map(len, cells.values()))} clips, transcribed with saaras:v4)")
    print(f"{'pace':>5} {'temp':>5} {'clips':>6} {'wrong words':>14} {'number words lost':>18} {'take diff':>10} {'seconds':>8}")
    by_pace = collections.defaultdict(list)
    for (pace, temp), rows in sorted(cells.items()):
        wrong = sum(edits(words(r["text"]), words(r["transcript"])) for r in rows)
        n = sum(len(words(r["text"])) for r in rows)
        numbers = lost = 0
        for r in rows:
            heard = collections.Counter(w.lower() for w in NUMBER.findall(r["transcript"]))
            for w, c in collections.Counter(w.lower() for w in NUMBER.findall(r["text"])).items():
                numbers += c
                lost += max(0, c - heard[w])
        takes = collections.defaultdict(dict)
        for r in rows:
            takes[(r["id"], r["sentence"])][r["take"]] = r["seconds"]
        diff = [abs(t[1] - t[2]) / ((t[1] + t[2]) / 2) for t in takes.values() if 1 in t and 2 in t]
        by_pace[pace] += diff
        for i, v in enumerate((wrong, n, lost, numbers)):
            total[i] += v
        print(f"{pace:5} {temp:5} {len(rows):6} {f'{wrong} of {n}':>14} {f'{lost} of {numbers}':>18} "
              f"{100 * statistics.mean(diff):9.1f}% {statistics.median(r['seconds'] for r in rows):8.2f}")
    print(f"all: wrong words {total[0]} of {total[1]}; number words lost {total[2]} of {total[3]}")
    for pace, diff in sorted(by_pace.items()):
        print(f"pace {pace}: take-to-take length difference {100 * statistics.mean(diff):.1f}% (all temperatures)")
    paces = sorted(by_pace)
    if len(paces) == 2:
        sec = {p: collections.defaultdict(list) for p in paces}
        for (pace, _), rows in cells.items():
            for r in rows:
                sec[pace][(r["id"], r["sentence"])].append(r["seconds"])
        gap = [statistics.mean(sec[paces[0]][k]) - statistics.mean(sec[paces[1]][k]) for k in sec[paces[0]]]
        print(f"a line at pace {paces[0]} is {statistics.median(gap):.2f} s longer than at pace {paces[1]} (median over the lines)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    pace_test()
    temperature_test()
