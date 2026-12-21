"""The two English aligners. Both are wav2vec2-style CTC models on the same 20 ms frame grid (english_alignment/ctc.py).

- MMS (torchaudio.pipelines.MMS_FA): Meta's forced-alignment model, the primary aligner, as in Part A. Its
  alphabet is the 26 Latin letters plus the apostrophe, so English goes in as it is: no romanisation (Part A
  passed Hindi through uroman first).
- English wav2vec2 (torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H): an English ASR model fine-tuned on
  960 h of LibriSpeech. It replaces Part A's Hindi wav2vec2 as the second opinion on every word, and its greedy
  transcript replaces IndicConformer as the transcript check (does the audio say the target text?).

Loading the bundles and the forced_align / merge_tokens calls in ctc.py follow torchaudio's forced-alignment
tutorials, as in Part A.
"""
import unicodedata

import numpy as np
import torch
import torchaudio

from english_alignment.ctc import align_words, run_with_cpu_fallback


def letters(word):
    """'Don't,' -> "don't"; 'café' -> 'cafe'; 'twenty-five' -> 'twentyfive'; '...' -> ''.
    Apostrophes count only inside a word: quote marks around it are dropped."""
    plain = "".join(c for c in unicodedata.normalize("NFKD", word) if not unicodedata.combining(c)).lower()
    kept = "".join(c for c in plain if "a" <= c <= "z" or c in "'’")
    return kept.replace("’", "'").strip("'")


class _CTCModel:
    sample_rate = 16000
    device = "cpu"

    def _emission(self, wave_16k):
        x = torch.from_numpy(np.ascontiguousarray(wave_16k, dtype=np.float32))[None]

        def forward(x):
            emissions, _ = self.model(x)
            return torch.log_softmax(emissions[0], dim=-1)
        with torch.inference_mode():
            return run_with_cpu_fallback(self.model, forward, x, self.device)


class MMSAligner(_CTCModel):
    name = "mms"
    source = "torchaudio.pipelines.MMS_FA"

    def __init__(self, device="cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        bundle = torchaudio.pipelines.MMS_FA
        self.model = bundle.get_model(with_star=False).to(self.device).eval()
        self.vocabulary = bundle.get_dict(star=None)
        self.blank = self.vocabulary["-"]

    def tokens(self, word):
        return [self.vocabulary[c] for c in letters(word)]

    def emission(self, wave_16k):
        return self._emission(wave_16k)

    def align(self, wave_16k, words, log_probs):
        spans, _ = align_words(log_probs, [self.tokens(w) for w in words], self.blank, len(wave_16k), self.sample_rate)
        return spans


class EnglishWav2Vec2Aligner(_CTCModel):
    name = "english_w2v2"
    source = "torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H"

    def __init__(self, device="cuda"):
        self.device = device if torch.cuda.is_available() else "cpu"
        bundle = torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H
        self.model = bundle.get_model().to(self.device).eval()
        self.labels = bundle.get_labels()                     # ('-', '|', 'E', 'T', ...): blank, word separator, letters
        self.vocabulary = {c: i for i, c in enumerate(self.labels)}
        self.blank, self.separator = self.vocabulary["-"], self.vocabulary["|"]

    def tokens(self, word):
        return [self.vocabulary[c.upper()] for c in letters(word)]

    def emission(self, wave_16k):
        return self._emission(wave_16k)

    def greedy_text(self, log_probs):
        """Best-path transcript, lower case, words separated by spaces."""
        out, previous = [], None
        for i in log_probs.argmax(dim=-1).tolist():
            if i != previous and i != self.blank:
                out.append(" " if i == self.separator else self.labels[i].lower())
            previous = i
        return " ".join("".join(out).split())

    def align(self, wave_16k, words, log_probs):
        spans, _ = align_words(log_probs, [self.tokens(w) for w in words], self.blank, len(wave_16k),
                               self.sample_rate, separator=self.separator)
        return spans
