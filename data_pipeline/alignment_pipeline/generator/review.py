# The reviewers' list: where in each clip a person should listen first.
#
# Transcripts must be verbatim, but the team's transcripts are the scripts the
# speakers read, so every reading slip is a transcript error. The clip-level check
# only catches clips that drift far from the script. This list points at the spots
# worth a listen, with times from the word alignment:
#
#   number             every spoken number, with the ID-code letters inside it. Numbers
#                      are where readers slip most (ज़ीरो for शून्य, a digit dropped), and
#                      numbers and entities are what the final model is scored on.
#   heard_differently  the checker ASR heard other words here than the transcript has
#   not_heard          transcript words the ASR did not hear at all
#   extra              words the ASR heard that the transcript lacks: a repetition, a
#                      filler or an added word, which the word flags rarely catch
#
# Differences that are only spelling (सरिता / सरीता, स्वीट्स / स्वीट) are left out.
# An item is a pointer, not a verdict: ASR mistakes appear here too, so listen
# before changing the transcript.
import difflib

from preprocessor.numbers import AMBIGUOUS_NUMBER_WORDS, ENGLISH_NUMBER_WORDS, HINDI_NUMBER_WORDS, LETTER_NAMES
from preprocessor.text import char_similarity, fold

NUMBER_WORDS = {fold(w) for w in HINDI_NUMBER_WORDS + ENGLISH_NUMBER_WORDS}
AMBIGUOUS = {fold(w) for w in AMBIGUOUS_NUMBER_WORDS}
# Letter names that are also everyday words (के, जी, आई ...) only count inside a number run
# if they are not one of these.
CODE_LETTERS = {fold(v) for v in LETTER_NAMES.values()} - {fold(w) for w in ("के", "जी", "आई", "पी", "सी", "ओ", "ई")}
# Spoken variants of the same word, so they do not show up as differences.
SAME_WORD = {fold(a): fold(b) for a, b in (("छः", "छह"), ("छे", "छह"), ("ये", "यह"), ("वो", "वह"))}
SPELLING_SIMILARITY = 0.6          # a replaced stretch this similar (by characters) is a spelling variant


def _canonical(word):
    w = fold(word)
    return SAME_WORD.get(w, w)


# [(first, last)] word-index ranges that say a number.
def number_runs(words):
    kinds = ["number" if fold(w) in NUMBER_WORDS else "letter" if fold(w) in CODE_LETTERS else None for w in words]
    runs, i = [], 0
    while i < len(words):
        if kinds[i] is None:
            i += 1
            continue
        j = i
        while j + 1 < len(words) and kinds[j + 1]:
            j += 1
        has_number = any(kinds[k] == "number" for k in range(i, j + 1))
        if has_number and (j > i or fold(words[i]) not in AMBIGUOUS):
            runs.append((i, j))
        i = j + 1
    return runs


# [(kind, first, last, transcript words, heard words)] where the ASR's text differs.
# For "extra", first is the index of the word the extra speech comes before.
def asr_differences(words, asr_text):
    heard_words = asr_text.split()
    ref, hyp = [_canonical(w) for w in words], [_canonical(w) for w in heard_words]
    items = []
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(a=ref, b=hyp, autojunk=False).get_opcodes():
        said, heard = " ".join(words[a0:a1]), " ".join(heard_words[b0:b1])
        if op == "replace" and char_similarity(said, heard) < SPELLING_SIMILARITY:
            items.append(("heard_differently", a0, a1 - 1, said, heard))
        elif op == "delete" and len("".join(ref[a0:a1])) >= 4:          # not a short word the ASR swallowed
            items.append(("not_heard", a0, a1 - 1, said, ""))
        elif op == "insert" and len("".join(hyp[b0:b1])) >= 3:           # not a stray syllable
            items.append(("extra", a0, a0 - 1, "", heard))
    return items


# Every item for one clip, in time order, as dicts ready for qa.jsonl and review.csv.
def review_items(words, times, duration, asr_text):
    def span(first, last):
        if last < first:                                                 # an insertion between two words
            return (times[first - 1][1] if first > 0 else 0.0), (times[first][0] if first < len(times) else duration)
        return times[first][0], times[last][1]

    found = [("number", a, b, " ".join(words[a:b + 1]), "") for a, b in number_runs(words)]
    found += asr_differences(words, asr_text)
    items = []
    for kind, first, last, said, heard in found:
        start, end = span(first, last)
        items.append({"kind": kind, "start": round(start, 3), "end": round(end, 3), "transcript": said, "heard": heard})
    return sorted(items, key=lambda x: (x["start"], x["kind"]))
