"""The CTC forced-alignment step shared by both models.

Both models are wav2vec2-style: their conv front-end hops 320 samples (20 ms at
16 kHz) per output frame and the first frame covers 400 samples, so a clip of n
samples gives (n - 400) // 320 + 1 frames and frame i starts at i * 20 ms.
"""
from dataclasses import dataclass

import torch
import torchaudio.functional as F

HOP = 320
RECEPTIVE_FIELD = 400


@dataclass
class WordSpan:
    start: float      # seconds
    end: float        # seconds
    score: float      # mean emission probability of the word's tokens, 0..1
    n_tokens: int


def frame_count(n_samples):
    return (n_samples - RECEPTIVE_FIELD) // HOP + 1


def run_with_cpu_fallback(model, forward, x, device):
    """forward(x on device) -> tensor on CPU. On a CUDA out-of-memory error the model and
    input move to the CPU for this one call, then the model goes back."""
    try:
        return forward(x.to(device)).cpu()
    except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
        message = str(e).lower()
        if not isinstance(e, torch.cuda.OutOfMemoryError) and "out of memory" not in message \
                and "memoryallocation" not in message:
            raise
        torch.cuda.empty_cache()
        model.to("cpu")
        try:
            return forward(x.to("cpu")).cpu()
        finally:
            model.to(device)


def align_words(log_probs, word_tokens, blank, n_samples, sample_rate, separator=None):
    """Viterbi-align each word's token list to a (frames, vocabulary) log-prob matrix.

    separator: a token placed between words (wav2vec2 ASR models emit '|' there);
    its frames belong to no word. Words without tokens get None.
    Returns (one WordSpan or None per word, seconds per frame)."""
    n_frames = log_probs.shape[0]
    frame_s = HOP / sample_rate if n_frames == frame_count(n_samples) else n_samples / sample_rate / n_frames
    targets, owner = [], []                       # owner[k]: word index of target k, -1 for separators
    for word_index, tokens in enumerate(word_tokens):
        if not tokens:
            continue
        if separator is not None and targets:
            targets.append(separator)
            owner.append(-1)
        targets += tokens
        owner += [word_index] * len(tokens)
    spans = [None] * len(word_tokens)
    if not targets:
        return spans, frame_s
    repeats = sum(1 for a, b in zip(targets, targets[1:]) if a == b)
    if n_frames < len(targets) + repeats:
        raise ValueError(f"audio too short for the text: {n_frames} frames for {len(targets)} tokens")

    labels, scores = F.forced_align(log_probs[None].float(), torch.tensor([targets], dtype=torch.int32), blank=blank)
    token_spans = F.merge_tokens(labels[0], scores[0].exp(), blank=blank)
    if len(token_spans) != len(targets):
        raise RuntimeError(f"alignment returned {len(token_spans)} spans for {len(targets)} tokens")

    by_word = {}
    for token_span, word_index in zip(token_spans, owner):
        if word_index >= 0:
            by_word.setdefault(word_index, []).append(token_span)
    for word_index, tokens in by_word.items():
        frames = sum(t.end - t.start for t in tokens)
        score = sum(t.score * (t.end - t.start) for t in tokens) / frames if frames else 0.0
        spans[word_index] = WordSpan(tokens[0].start * frame_s, tokens[-1].end * frame_s, float(score), len(tokens))
    return spans, frame_s
