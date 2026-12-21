# Live Hindi → English speech translation

A 3-billion-parameter speech model that listens to Hindi and speaks the English translation **while the speaker
is still talking**. One model does everything: there is no speech recogniser, text translator or text-to-speech
system around it.

[![Preview of the demo: Hindi above, English below, on one time axis](demo/preview.gif)](demo/demo.mp4)

**[Watch the demo with sound](demo/demo.mp4)** (2 min). It shows real sessions recorded with the model running on one
H100 GPU, played back at their original timing.

> **Model weights are not included.** Our model is fine-tuned from a checkpoint Sarvam AI provided for this
> competition, and the rules limit that checkpoint, and any model made from it, to the competition.

Built by Team 2477 for the Sarvam AI problem statement of Inter IIT Tech Meet 15.0 (November and December 2026). **Rank: 6 / 23.** See [the team](#team).

## Results

415 test clips from 38 speakers the model never heard in training, scored once, after every choice was made:

| | Base model | Ours |
|---|---|---|
| BLEU (translation quality) | 30.77 | **47.29** |
| Lag behind the speaker (LAAL) | 3.91 s | **3.02 s** |
| Rupee amounts, including lakh and crore | 82.1 % | **97.7 %** |
| Phone, account and ID numbers | 36.4 % | **76.9 %** |
| Negations kept | 90.9 % | **95.3 %** |
| Names | 72.5 % | **77.0 %** |

The base model is Sarvam's Hindi-to-English fine-tune of Kyutai's Hibiki-Zero 3B. Scores are measured with our own
scorer on the English **audio**: Whisper large-v3 writes down what a listener would hear, so its mistakes count
against the model. 95 % ranges and every other metric are in [model_card.md](model_card.md).

## How it works

```mermaid
flowchart LR
    A["130 h of real Hindi<br/>1,949 speakers"] --> B["Transcripts, word times,<br/>English translations"]
    B --> C["18,973 training pairs<br/>English placed 3 to 4.5 s<br/>behind the Hindi"]
    C --> D["Supervised training<br/>LoRA, 2,000 steps"]
    D --> E["GRPO<br/>rewards correct words<br/>spoken early"]
    E --> F["Live WebSocket server<br/>80 ms in, 80 ms out"]
```

1. **Data.** Short IndicVoices and HiACC recordings are joined into clips of up to 60 s, and volunteers recorded
   scripts full of names, amounts and phone numbers, which ordinary speech rarely contains.
2. **Training pairs.** The English is spoken by a synthetic voice and placed sentence by sentence on the Hindi
   timeline. How far behind it is placed teaches the model when to speak.
3. **Supervised training** raised validation BLEU from 29.2 to 40.7 and cut the lag from 4.2 s to 3.5 s.
4. **GRPO** (reinforcement learning on the model's own translations) then improved quality and lag together. The
   key was changing the paper's reward so that speaking early no longer counted as a mistake.
5. **Serving.** The model takes 80 ms of Hindi and returns 80 ms of English, step by step, with no look-ahead.

## Try the demo without a GPU

The demo window can replay the recorded sessions on any PC with Python:

```
cd demo
python -m pip install aiohttp numpy sounddevice
python live_demo.py --replay sessions
```

Pick a session and press Enter. No model runs during a replay; see [demo/README.md](demo/README.md).

## Read more

| | |
|---|---|
| [report/report.pdf](report/report.pdf) | the full technical report (13 pages) |
| [WHAT_DID_NOT_WORK.md](WHAT_DID_NOT_WORK.md) | failed runs, what they taught us, and what the model still gets wrong |
| [TRAINING.md](TRAINING.md) | every training step, setting and command |
| [model_card.md](model_card.md), [data_card.md](data_card.md) | the model and the data in detail |
| [NOT_INCLUDED.md](NOT_INCLUDED.md) | what was left out of this repository, and why |

## What is in each folder

| Folder | What it holds |
|---|---|
| `demo/` | the demo window, recorded sessions and the video |
| `data_pipeline/` | builds the Hindi dataset: stitching, transcripts, word times, translation, audit |
| `pairs/` | builds the training pairs: English speech, its word times, placement on the Hindi timeline |
| `finetuner_initial/` | the trainer: supervised LoRA and GRPO |
| `eval/` | the held-out split and the scoring scripts |
| `container/` | the live streaming server |
| `cluster_scripts/`, `configs/` | the scripts as run on the GPU cluster, and the model settings |
| `training_logs/` | logs of every trial and full run, model outputs and scores |
| `names_split/`, `pair_manifests/` | names scored by kind; settings and a sample of the training pairs |

## What you can run

| | Needs |
|---|---|
| Demo replay | nothing beyond this repository |
| Scorer checks: `python eval/score.py --self-test` | nothing beyond this repository |
| Server protocol test with a stand-in model ([container/README.md](container/README.md)) | only `aiohttp` |
| Training, scoring and live translation | the dataset, the base weights and a GPU. The dataset and weights are not public |

## Team

1. [Himanshu](https://github.com/glassHandle)
2. [Hutansh Sharma](https://github.com/hutanshSharma)
3. [Sanyam Kansal](https://github.com/sanyam7700)
4. [Deepesh Sonkar](https://github.com/deepesh16s)
5. [Yashaswa Mathur](https://github.com/YASHASWAMATHUR)
6. [Hemant Nagar](https://github.com/LASTHALFBLOODPRINCE)
7. [Prithvi Singh Solanki](https://github.com/solanki-singh-prithvi)
8. [Daksh Gupta](https://github.com/Daksh0212)

## Credits and rights

Built on work by Kyutai, Sarvam AI, AI4Bharat and the HiACC authors. **No open-source licence is granted for this
code.** See [NOTICE.md](NOTICE.md).
