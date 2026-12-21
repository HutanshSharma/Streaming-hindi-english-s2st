# Hindi wav2vec2 CTC model (Harveenchadha/vakyansh-wav2vec2-hindi-him-4200, MIT).
#
# Its vocabulary is Devanagari characters plus '|' between words, so it aligns
# the transcript as written, with no romanisation. Its greedy output is also the
# ASR transcript used to check that the transcript matches the speech.
#
# Two quirks are handled here:
# - It was fine-tuned in fairseq, where the CTC blank is "<s>" (id 0); the Hugging
#   Face config says "<pad>" (id 1). The real blank is picked from the first clip:
#   it is the label the model emits on most frames.
# - Fed a whole 40-60 s phone recording at once, it can output blank almost
#   everywhere. It is therefore run in 20 s windows with a 15 s hop; the first
#   2.5 s of every window after the first are discarded because a window's
#   edges are less reliable.
import os

import torch

from preprocessor.text import nfc
from wordalignment.ctc import HOP, RECEPTIVE_FIELD, align_words, frame_count, run_with_cpu_fallback

os.environ.setdefault("USE_TF", "0")                 # transformers must not import TensorFlow
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")

REPO = "Harveenchadha/vakyansh-wav2vec2-hindi-him-4200"
REVISION = "e2568c3f7868d8aa3aaabcf28fa100d10d54c170"     # the snapshot the 100 h build was aligned with


class HindiWav2Vec2Aligner:
    name = "hindi_w2v2"
    sample_rate = 16000

    def __init__(self, device="cuda", window_s=20.0, hop_s=15.0, edge_s=2.5):
        from huggingface_hub import snapshot_download
        from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
        self.device = device if torch.cuda.is_available() else "cpu"
        # max_workers=1: one file at a time. With several download threads the Hub client's check for symbolic-link
        # support races on Windows without Developer Mode, and the first download fails with WinError 1314.
        self.source = snapshot_download(REPO, revision=REVISION,
                                        allow_patterns=["*.json", "*.bin", "*.txt", "*.safetensors"],
                                        ignore_patterns=["language_model/*"], max_workers=1)
        self.processor = Wav2Vec2Processor.from_pretrained(self.source)
        self.model = Wav2Vec2ForCTC.from_pretrained(self.source).to(self.device).eval()
        tokenizer = self.processor.tokenizer
        self.vocabulary = tokenizer.get_vocab()
        self.characters = {i: c for c, i in self.vocabulary.items()}
        self.separator = self.vocabulary.get(tokenizer.word_delimiter_token)
        self.blank_candidates = sorted({self.vocabulary.get("<s>", 0), tokenizer.pad_token_id})
        self.blank = None                                          # decided on the first clip
        self.special = {i for i in (tokenizer.pad_token_id, tokenizer.bos_token_id, tokenizer.eos_token_id,
                                    tokenizer.unk_token_id) if i is not None} | set(self.blank_candidates)
        frames_per_s = self.sample_rate / HOP
        self.window, self.hop, self.edge = int(window_s * frames_per_s), int(hop_s * frames_per_s), int(edge_s * frames_per_s)

    def tokens(self, word):
        return [self.vocabulary[c] for c in nfc(word) if c in self.vocabulary]

    def _logits(self, features):
        return run_with_cpu_fallback(self.model, lambda x: self.model(x[None]).logits[0], features, self.device)

    def _pick_blank(self, log_probs):
        if self.blank is None:
            best = log_probs.argmax(dim=-1)
            counts = {c: int((best == c).sum()) for c in self.blank_candidates}
            self.blank = max(counts, key=counts.get)
            if counts[self.blank] < 0.2 * log_probs.shape[0]:
                raise RuntimeError(f"no blank-like label found in the emission: {counts}")

    # Frame-level log-probabilities, computed window by window on the exact frame grid.
    @torch.inference_mode()
    def emission(self, wave_16k):
        features = self.processor(wave_16k, sampling_rate=self.sample_rate, return_tensors="pt").input_values[0]
        n_samples, n_frames = len(features), frame_count(len(features))
        logits, first = None, 0
        while True:
            start, stop = HOP * first, min(n_samples, HOP * (first + self.window) + (RECEPTIVE_FIELD - HOP))
            window = self._logits(features[start:stop])
            if logits is None:
                logits = torch.full((n_frames, window.shape[1]), float("nan"))
            usable = min(window.shape[0], n_frames - first)
            skip = 0 if first == 0 else min(self.edge, usable)
            logits[first + skip:first + usable] = window[skip:usable]
            if first + usable >= n_frames or stop >= n_samples:
                break
            first += self.hop
        missing = torch.isnan(logits[:, 0])
        if missing.any():                                          # at most a frame or two at the very end
            logits[missing] = self._logits(features)[missing]
        log_probs = torch.log_softmax(logits, dim=-1)
        self._pick_blank(log_probs)
        return log_probs

    # Best-path Devanagari transcript. Repeats are collapsed before the blank is
    # removed (the Hugging Face decoder does it the other way round and loses
    # doubled letters).
    def greedy_text(self, log_probs):
        out, previous = [], None
        for i in log_probs.argmax(dim=-1).tolist():
            if i != previous and i not in self.special:
                out.append(" " if i == self.separator else self.characters[i])
            previous = i
        return " ".join("".join(out).split())

    def align(self, wave_16k, words, log_probs):
        spans, _ = align_words(log_probs, [self.tokens(w) for w in words], self.blank, len(wave_16k),
                               self.sample_rate, separator=self.separator)
        return spans
