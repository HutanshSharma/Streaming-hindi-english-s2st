# Sentence punctuation for transcripts that come without it.
#
# IndicVoices text has no punctuation and HiACC only a little, but every sentence of the
# dataset must end in sentence-final punctuation, and translations are per sentence. So a
# punctuation model marks the text, and the marks split it into sentences.
#
# The model is AI4Bharat Cadence (MIT; Gemma-3-1B turned into a bidirectional token
# classifier). For every token it predicts the punctuation mark that follows it. That makes
# one rule easy to guarantee: **no word ever changes**. The marks are applied to our own
# word list, and the result is checked word for word before it is returned.
#
# What was learnt by trying it on real clips (docs/design_decisions.md):
# - It must be given plain text. Fed a list of words the usual token-classification way,
#   the tokenizer glues them differently and the model marks nothing but the end.
# - It also predicts hyphens ("धीरे- धीरे"). A hyphen would become part of the word, so
#   only comma, danda, question mark and exclamation mark are kept.
# - Spontaneous speech can run 60-80 words between full stops. Such sentences are split at
#   their commas (max_words), because the translation model turns very long sentences into
#   romanised Hindi, and short sentences are better targets for a streaming model.
import re

import torch

from preprocessor.text import tokenize

REPO = "ai4bharat/Cadence"
REVISION = "dfe4b9f7d5c965ccce90adf8d2f99c0148a8dc76"
FINAL = ("।", "?", "!")
KEEP = {",": ",", "।": "।", ".": "।", "?": "?", "!": "!", "॥": "।"}     # label character -> what is written
MAX_TOKENS = 280          # the model's own package works in windows of 300 tokens
OVERLAP_WORDS = 5         # the last words of a window are marked again, with context on both sides
TRAILING_MARK_RE = re.compile(r"([।?!,.॥])[\"'’”)\]]*$")


# The mark to write for a model label such as "O", ",", "।" or '?"' ("" for none).
def mark_of(label):
    if label in ("O", "..."):
        return ""
    return next((KEEP[c] for c in label if c in KEEP), "")


# (words, marks) of a text that may already carry some punctuation (HiACC).
# words are tokenize(text); marks[i] is the mark written after word i, or "".
def existing_marks(text):
    words, marks = [], []
    for raw in text.split():
        pieces = tokenize(raw)
        m = TRAILING_MARK_RE.search(raw)
        mark = KEEP.get(m.group(1), "") if m else ""
        if not pieces:                                 # punctuation standing alone belongs to the word before
            if marks and mark and not marks[-1]:
                marks[-1] = mark
            continue
        words += pieces
        marks += [""] * (len(pieces) - 1) + [mark]
    return words, marks


class Punctuator:
    name = "cadence"

    def __init__(self, device="cuda"):
        from transformers import AutoModel, AutoTokenizer
        self.device = device if torch.cuda.is_available() else "cpu"
        self.dtype = torch.bfloat16 if self.device == "cuda" else torch.float32
        self.tokenizer = AutoTokenizer.from_pretrained(REPO, revision=REVISION)
        self.model = AutoModel.from_pretrained(REPO, revision=REVISION, trust_remote_code=True, torch_dtype=self.dtype,
                                               attn_implementation="eager").to(self.device).eval()
        self.labels = {int(k): v for k, v in self.model.config.id2label.items()}
        self.source = f"{REPO}@{REVISION}"

    # Tokenise " ".join(words): (encoding, offsets, character index just past each word).
    def _token_ends(self, words):
        ends, position = [], 0
        for word in words:
            position += len(word)
            ends.append(position)
            position += 1
        encoding = self.tokenizer(" ".join(words), return_offsets_mapping=True, return_tensors="pt")
        offsets = encoding.pop("offset_mapping")[0].tolist()
        return encoding, offsets, ends

    # Marks for words that fit one window. A word's mark is the label of its last token.
    def _window(self, words):
        encoding, offsets, ends = self._token_ends(words)
        with torch.no_grad(), torch.autocast(self.device, dtype=self.dtype, enabled=self.device == "cuda"):
            predicted = self.model(**encoding.to(self.device)).logits.argmax(-1)[0].tolist()
        marks, w = [""] * len(words), 0
        for (start, end), label in zip(offsets, predicted):
            if end <= start:                           # a special token
                continue
            while w < len(words) and end > ends[w]:    # the word that holds this token's last character
                w += 1
            if w == len(words):
                break
            if end == ends[w]:
                marks[w] = mark_of(self.labels[label])
        return marks

    # The mark after each word: "", ",", "।", "?" or "!".
    def marks(self, words):
        if not words:
            return []
        _, offsets, ends = self._token_ends(words)
        tokens_up_to, w = [0] * (len(words) + 1), 0    # tokens_up_to[i]: tokens in words[:i]
        for start, end in offsets:
            if end <= start:
                continue
            while w < len(words) and end > ends[w]:
                w += 1
            if w < len(words):
                tokens_up_to[w + 1] += 1
        for i in range(len(words)):
            tokens_up_to[i + 1] += tokens_up_to[i]
        if tokens_up_to[-1] <= MAX_TOKENS:
            return self._window(words)

        marks, position, context = [""] * len(words), 0, 0
        while position < len(words):
            end = position + 1                          # always take at least one new word
            while end < len(words) and tokens_up_to[end + 1] - tokens_up_to[context] <= MAX_TOKENS:
                end += 1
            window = self._window(words[context:end])
            last_window = end == len(words)
            keep_until = end if last_window else max(position + 1, end - OVERLAP_WORDS)
            marks[position:keep_until] = window[position - context:keep_until - context]
            position = keep_until
            # context for the next window: back to the second-last sentence end, within 30 % of a window
            sentence_ends = [i for i in range(context, position) if marks[i] in FINAL]
            context = sentence_ends[-2] + 1 if len(sentence_ends) >= 2 else context
            while tokens_up_to[position] - tokens_up_to[context] > 0.3 * MAX_TOKENS:
                context += 1
        return marks


# A mark the corpus already has wins; the model fills the gaps.
def merge_marks(corpus_marks, model_marks):
    return [c or m for c, m in zip(corpus_marks, model_marks)]


# Split marked words into sentences. Returns sentence strings whose words, in order, are
# exactly `words` (checked). Every sentence ends in । ? or !; a sentence longer than
# max_words is split at the comma nearest its middle, again and again.
def sentences_from(words, marks, max_words=40):
    if not words:
        return []
    groups, current = [], []
    for word, mark in zip(words, marks):
        current.append([word, mark])
        if mark in FINAL:
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    groups[-1][-1][1] = groups[-1][-1][1] if groups[-1][-1][1] in FINAL else "।"

    def split(group):
        if len(group) <= max_words:
            return [group]
        commas = [i for i, (_, mark) in enumerate(group[:-1]) if mark == ","]
        if not commas:
            return [group]
        cut = min(commas, key=lambda i: abs(i + 1 - len(group) / 2))
        group[cut][1] = "।"
        return split(group[:cut + 1]) + split(group[cut + 1:])

    sentences = [" ".join(word + mark for word, mark in piece) for group in groups for piece in split(group)]
    if [w for s in sentences for w in tokenize(s)] != list(words):
        raise ValueError("punctuation changed the words; refusing to return it")
    return sentences
