"""Paths and the constants every part of the fine-tuner shares.

No path is fixed: each one below is a default relative to the project root (the folder that holds
finetuner_initial/), and main.py's arguments replace them (--root, --work, --weights, --upstream, --hindi-manifest,
--hindi-audio, --clips, --split; see `python main.py -h`). main.py passes them on as the FT_* environment
variables read here, so they can also be set in the environment. Everything the fine-tuner writes goes under
the work folder (default finetuner_initial/work/).
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("FT_ROOT", HERE.parent))



def _path(name, default):
    return Path(os.environ[name]) if os.environ.get(name) else default


BASE_WEIGHTS = _path("FT_WEIGHTS", ROOT / "sarvam-base-checkpoint" / "model.safetensors")
UPSTREAM = _path("FT_UPSTREAM", ROOT / "hibiki-zero-upstream")      # config.json, tokenizer, Mimi weights
HINDI_MANIFEST = _path("FT_HINDI_MANIFEST", ROOT / "data" / "submitted" / "manifest_translated.jsonl")
HINDI_AUDIO = _path("FT_HINDI_AUDIO", ROOT / "data" / "submitted")   # + record["audio"]
CLIPS = _path("FT_CLIPS", ROOT / "final" / "clips")      # clips.jsonl + audio/ (the Bulbul clip of every sentence)
SPLIT = _path("FT_SPLIT", ROOT / "final" / "split.json")

WORK = Path(os.environ.get("FT_WORK", HERE / "work"))
CODES = WORK / "codes"                                   # token grids made by `prepare`
RUNS = WORK / "runs"                                     # one folder per training run


def runs(toy=False):
    """Where runs go. Toy runs get their own folder, so a real run never resumes from a toy checkpoint."""
    return WORK / "toy" / "runs" if toy else RUNS

SR = 24000
FRAME = 1920                                             # samples per 80 ms Mimi frame
FPS = 12.5
N_OUT = 16                                               # English codebooks the model predicts
N_IN = 16                                                # Hindi codebooks it listens to

# Text stream ids (hibiki-zero-upstream/config.json and the tokenizer)
PAD, EPAD, EOS = 3, 0, 2
ZERO = -1                                                # "nothing here": no input embedding, no loss
INPUT_EOS = 2048                                         # = Mimi's cardinality: marks the end of the Hindi

# Conventions measured on the base model's own outputs (see README, "Conventions")
HINDI_SHIFT = 1          # grid frame s holds Hindi frame s-1 (frame 0 holds the 2nd warm-up silence frame)
EOS_GAP = 7              # text EOS this many frames after the last English word's audio ends ...
EOS_AFTER_INPUT = 2      # ... but never earlier than this many frames after the Hindi's end frame
TAIL_FRAMES = 188        # 15 s of silence encoded after every Hindi clip: the longest English tail a training
                         # pair or a GRPO rollout may have (the serving limit is 30 s; the base model needs ~2 s)

BULBUL = {"model": "bulbul:v3", "speaker": "shubh", "language_code": "en-IN", "speech_sample_rate": 24000,
          "pace": 1.0, "temperature": 0.6}
