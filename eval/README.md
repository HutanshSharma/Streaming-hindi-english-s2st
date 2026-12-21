# eval: the held-out split and the scoring chain

Every score in the report, the slides and `training_logs/eval/` comes from the scripts in this folder. The same
chain scores every model, the unchanged base included; only the weights and the text sampling differ.

| File | What it is |
|---|---|
| `make_split.py` | holds out whole speakers before any pair is built (seed 0) and writes the three lists below |
| `held_out.txt` | all 943 records of the held-out speakers: never trained on |
| `validation.txt` | 438 of them, 10 to 60 s long (3.59 h, 41 speakers): every choice was made on these |
| `test.txt` | 415 of them, 10 to 60 s long (3.04 h, 38 speakers): run once, for the final figures |
| `split_summary.json` | what `make_split.py` printed: counts by source, length and content, and the held-out speakers |
| `run_model.py` | runs a model on a list of records as the container does (same loader, sampling from the config, seed 42) and saves the English audio, the text stream and the time of every text token |
| `transcribe_outputs.py` | transcribes that English audio with faster-whisper large-v3, with word times. Used for scoring only; not part of the system |
| `score.py` | compares the output with the dataset's English: BLEU, entities by kind, intent signals and lag, each with a 95 % range. `--self-test` runs its 47 checks |
| `text_audio_offset.py` | measures how the model's text tokens sit against its own speech; it showed that the text needs no shift when building the token grids |
| `make_hf_splits.py` | writes the train, validation, test and held_out_other files of the Hugging Face dataset repository from the lists above, copying the manifest's lines byte for byte |
| `requirements.txt` | the packages of the chain at the cluster's versions (faster-whisper 1.2.1 for `transcribe_outputs.py`; torch, moshi and hibiki-zero for `run_model.py`). `score.py`, `make_split.py` and `make_hf_splits.py` need only the standard library |

The validation and test clips are 10 to 60 s long because the evaluation sessions are. The 90 shorter records of
the held-out speakers are in neither list and are not trained on either (`held_out_other` on Hugging Face).

## Scoring a model

```
python eval/run_model.py --ids eval/test.txt --manifest <dataset>/manifest.jsonl --audio-root <dataset> \
    --config-path <config.json> --tokenizer <upstream>/tokenizer_spm_48k_multi6_2.model \
    --mimi-weight <upstream>/mimi-pytorch-e351c8d8@125.safetensors --model-weight <model.safetensors> --out <run>
python eval/transcribe_outputs.py --run <run>
python eval/score.py --run <run> --manifest <dataset>/manifest.jsonl [--compare <other run>/scores.json]
```

`<config.json>` sets the sampling: `configs/final_config.json` for the submitted model (text temperature 0.5,
top-k 25). `run_model.py` takes `--seed` (default 42) and `--lora-weight` for an unmerged adapter. Every
reported score uses seed 42; `../cluster_scripts/score_seeds.sh` ran the submitted model on the 438 validation
clips with seeds 1 and 2 as well, and the seed moved BLEU by at most 0.28 and LAAL by 0.06 s
(`../model_card.md`, "How much the decoding seed moves the scores").

`score.py` writes `scores.json`, `entity_errors.csv` (every reference name or number not found) and prints a
report. Every figure is given twice: on the recognised speech (what a listener hears) and on the model's own
text stream. A run folder holds everything needed to score it again without the GPU: `score.py` on the saved
`outputs.jsonl` and `asr.jsonl` gives the same `scores.json`.

`TRAINING.md`, section 7, says which runs were scored and with which scorer version.

Python 3.10; `run_model.py` needs the GPU environment of `finetuner_initial/` (torch, moshi, hibiki-zero),
`transcribe_outputs.py` needs faster-whisper, and `score.py`, `make_split.py` and `make_hf_splits.py` use the
standard library only.
