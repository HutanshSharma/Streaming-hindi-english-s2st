# The ASR behind the clip-level transcript check: AI4Bharat IndicConformer (600M, multilingual, MIT).
#
# The check asks "does the transcript match what was said?" by comparing it with
# what an ASR hears. This model hears Hindi far better than the Hindi wav2vec2
# aligner (docs/benchmark.md, "Choosing the transcript checker"), so it is used for
# the check only. It does not place words: its CTC output steps are 80 ms, four
# times coarser than the aligners' 20 ms grid.
#
# Like every ASR trained on short utterances, it loses its place on long audio: fed
# a whole 34-59 s recording, it stops transcribing for 15-30 words after a pause.
# So the audio is cut into pieces of at most 15 s, each cut at the quietest 100 ms
# near the limit, and the pieces' text is joined. On the team's 180 recordings,
# pieces of 10 or 15 s lose nothing; 20 s pieces lose speech again.
#
# Only the files the check needs are loaded (feature extractor, encoder, CTC head,
# vocabulary), from a pinned revision of the Hugging Face repo. The repo is gated:
# accept its terms once at https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual
# The inference steps (feature extractor, encoder, CTC head, language mask, greedy path) follow the
# repo's own model_onnx.py (MIT); they are rewritten here to load only those files.
import json
import os

import numpy as np
import torch

REPO = "ai4bharat/indic-conformer-600m-multilingual"
REVISION = "2a77d305038dfc502fd9464e7d028b90381976cb"
SAMPLE_RATE = 16000


# Sample positions [0, ..., len(wave)] that split wave into pieces of at most max_s seconds.
#
# Each cut falls at the quietest 100 ms within the last search_s seconds before the
# limit, so it lands in a pause rather than inside a word. A last piece shorter
# than 1 s joins the one before it (the model cannot read a sliver of audio).
def quiet_cuts(wave, max_s=15.0, search_s=3.0, sr=SAMPLE_RATE):
    hop = sr // 100                                                     # 10 ms energy frames
    n = len(wave) // hop
    if n == 0 or len(wave) <= max_s * sr:
        return [0, len(wave)]
    energy = np.convolve((np.asarray(wave[:n * hop], dtype=np.float32).reshape(n, hop) ** 2).mean(axis=1),
                         np.ones(10) / 10, mode="same")                 # 100 ms moving average
    cuts, start = [0], 0
    while len(wave) - start > max_s * sr:
        lo, hi = (start + int((max_s - search_s) * sr)) // hop, (start + int(max_s * sr)) // hop
        start = (lo + int(np.argmin(energy[lo:hi]))) * hop
        cuts.append(start)
    if len(cuts) > 1 and len(wave) - cuts[-1] < sr:
        cuts.pop()
    return cuts + [len(wave)]


class IndicConformerASR:
    name = "indic_conformer"
    sample_rate = SAMPLE_RATE

    def __init__(self, device="cuda", piece_s=15.0, language="hi"):
        import onnxruntime as ort
        from huggingface_hub import snapshot_download
        from huggingface_hub.errors import GatedRepoError

        try:
            root = snapshot_download(REPO, revision=REVISION, allow_patterns=["assets/*", "config.json"],
                                     max_workers=1)        # one file at a time, see hindi_wav2vec2.py
        except GatedRepoError as e:
            raise SystemExit(f"{REPO} is gated: accept its terms on Hugging Face while logged in, or run with "
                             f"--asr-check hindi_w2v2 to use the older checker. ({e})") from e
        assets = os.path.join(root, "assets")
        self.device = device if torch.cuda.is_available() else "cpu"
        self.piece_s, self.language = piece_s, language
        self.source = f"{REPO}@{REVISION}"

        # Feature extractor (TorchScript), encoder and CTC head (ONNX). The CTC head scores the
        # whole multilingual vocabulary; the language mask keeps this language's 256 tokens + blank.
        self.features = torch.jit.load(os.path.join(assets, "preprocessor.ts"), map_location=self.device)
        providers = [p for p in ("CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()]
        self.encoder = ort.InferenceSession(os.path.join(assets, "encoder.onnx"), providers=providers)
        self.ctc = ort.InferenceSession(os.path.join(assets, "ctc_decoder.onnx"), providers=providers)
        with open(os.path.join(root, "config.json"), encoding="utf-8") as f:
            self.blank = json.load(f)["BLANK_ID"]
        with open(os.path.join(assets, "vocab.json"), encoding="utf-8") as f:
            self.vocabulary = json.load(f)[language]
        with open(os.path.join(assets, "language_masks.json"), encoding="utf-8") as f:
            self.mask = np.array(json.load(f)[language], dtype=bool)

    def _piece_text(self, wave):
        if len(wave) < self.sample_rate // 5:                           # under 0.2 s: nothing to read
            return ""
        signal = torch.from_numpy(np.ascontiguousarray(wave, dtype=np.float32)).unsqueeze(0).to(self.device)
        with torch.no_grad():
            feats, length = self.features(input_signal=signal, length=torch.tensor([signal.shape[1]], device=self.device))
        encoded, encoded_length = self.encoder.run(["outputs", "encoded_lengths"],
                                                   {"audio_signal": feats.cpu().numpy(), "length": length.cpu().numpy()})
        logits = self.ctc.run(["logprobs"], {"encoder_output": encoded})[0][0, :int(encoded_length[0])]
        best = logits[:, self.mask].argmax(axis=-1)                     # greedy CTC path
        tokens = [int(t) for i, t in enumerate(best) if t != self.blank and (i == 0 or t != best[i - 1])]
        return "".join(self.vocabulary[t] for t in tokens).replace("▁", " ")

    # What the model hears in a 16 kHz mono clip of any length, as one line of Devanagari.
    def transcribe(self, wave_16k):
        cuts = quiet_cuts(wave_16k, self.piece_s)
        return " ".join(" ".join(self._piece_text(wave_16k[a:b]) for a, b in zip(cuts, cuts[1:])).split())
