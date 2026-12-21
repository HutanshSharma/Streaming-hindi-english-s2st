# MMS forced-alignment model (torchaudio.pipelines.MMS_FA).
#
# Meta's MMS aligner, trained for alignment across 1,100+ languages. Its alphabet
# is 27 Latin characters, so every Devanagari word is romanised with uroman first.
#
# Loading the bundle, the uroman romanisation and the forced_align / merge_tokens calls in
# wordalignment/ctc.py follow torchaudio's forced-alignment tutorials ("CTC forced alignment API
# tutorial" and "Forced alignment for multilingual data").
import numpy as np
import torch
import torchaudio

from preprocessor.text import nfc
from wordalignment.ctc import align_words, run_with_cpu_fallback


class MMSAligner:
    name = "mms"
    sample_rate = 16000
    source = "torchaudio.pipelines.MMS_FA"

    def __init__(self, device="cuda"):
        import uroman
        self.device = device if torch.cuda.is_available() else "cpu"
        bundle = torchaudio.pipelines.MMS_FA
        self.model = bundle.get_model(with_star=False).to(self.device).eval()
        self.vocabulary = bundle.get_dict(star=None)
        self.characters = {i: c for c, i in self.vocabulary.items()}
        self.blank = self.vocabulary["-"]
        self.uroman = uroman.Uroman()

    # Devanagari word -> the Latin characters MMS knows ('नमस्ते' -> 'namaste').
    def romanize(self, word):
        return "".join(c for c in self.uroman.romanize_string(nfc(word)).lower()
                       if c in self.vocabulary and c != "-")

    def tokens(self, word):
        return [self.vocabulary[c] for c in self.romanize(word)]

    # Frame-level log-probabilities for the whole clip.
    @torch.inference_mode()
    def emission(self, wave_16k):
        x = torch.from_numpy(np.ascontiguousarray(wave_16k, dtype=np.float32))[None]

        def forward(x):
            emissions, _ = self.model(x)
            return torch.log_softmax(emissions[0], dim=-1)
        return run_with_cpu_fallback(self.model, forward, x, self.device)

    # Best-path romanised transcript (no word boundaries), used as a second ASR check.
    def greedy_text(self, log_probs):
        out, previous = [], None
        for i in log_probs.argmax(dim=-1).tolist():
            if i != previous and i != self.blank:
                out.append(self.characters[i])
            previous = i
        return "".join(out)

    def align(self, wave_16k, words, log_probs):
        spans, _ = align_words(log_probs, [self.tokens(w) for w in words], self.blank, len(wave_16k), self.sample_rate)
        return spans
