# Data card: what the model was trained on, and everything used to make it

> **Public copy:** the dataset and most manifests described here are not published. See [NOT_INCLUDED.md](NOT_INCLUDED.md).

This card declares every dataset, open-weight model, licence and closed or paid API used to build the Part A
dataset and the Part B training pairs (problem statement, section 10.2). The dataset's own card, with its
format and statistics, is the `README.md` of the dataset repository; `data_pipeline/README.md` describes the
programs that built it.

## 1. The Part A dataset

Hindi speech with verbatim transcripts, word times, sentence times and one English translation per sentence.
Private; shared with the competition's organisers only.

| | |
|---|---|
| records | 19,916 |
| unique Hindi audio | 129.94 h (under the 200 h limit) |
| clips | 6.0 to 59.6 s, one speaker per clip, mono 16-bit 24 kHz WAV |
| speakers | 1,949 |
| sentences / words | 71,747 / 1,253,097 |

### Source datasets

| Source | Records | Hours | Licence | How it is used |
|---|---|---|---|---|
| IndicVoices, Hindi (`ai4bharat/IndicVoices`, revision `c96f9088f138cf89d419da7e8e643e1f05c00a87`) | 17,020 | 96.19 | CC BY 4.0 | consecutive chunks of one speaker stitched into clips of at most 60 s; the corpus's verbatim transcripts |
| HiACC, adult part (Hinglish Adult and Children Code-switched Corpus) | 298 | 1.26 | CC BY 4.0 | the same stitching; the corpus text, with the English words it writes in Latin letters written in Devanagari |
| Team recordings | 2,598 | 32.48 | the team's own; see the dataset's `LICENSE` | scripted read speech by 55 speakers who gave written consent, recorded on phones |

No synthetic Hindi speech is used: every record's `synthetic` field is false. The IndicVoices chunks and HiACC
files the records use are redistributed inside the dataset repository (`sources/`) under their CC BY 4.0 terms,
with attribution. Speaker ids are anonymous, and nothing in the dataset or in this repository identifies a
speaker.

### How the English was made

| Records | Method (the record's `translation_method` says which) |
|---|---|
| 15,607 stitched IndicVoices/HiACC clips | machine translation by Sarvam-Translate; the English was then read manually against the Hindi transcript, and where a translation was wrong the line was translated again with the help of Claude Sonnet 4.5, with the whole clip as context and one English line per Hindi sentence |
| 1,711 stitched clips | machine translation by Sarvam-Translate (IndicTrans2 for single lines of 6 clips, where another script was left in the English), reviewed and corrected manually; 1,173 of them were read again after the mid-term and corrected |
| 2,598 team recordings | the English reference of the pre-written recording script, checked manually; 1,122 of them were read again after the mid-term and corrected |

The rules the English follows (one line per Hindi sentence, lakh and crore kept, every name, negation and
question kept, self-corrections kept as spoken) are in `data_pipeline/final_english/README.md`.

Manual work can contain human error: a person can misjudge a translation, and such an error stays in the
dataset until someone finds it.

### Changes since the mid-term

Only the English and `translation_method` changed (stage 6 of the pipeline, `data_pipeline/final_english/`):
the English of 46,918 sentences in 17,280 records, and the `translation_method` of 17,902 records. The audio, the Hindi transcripts, the word times, the
sentence times, the record ids and the speakers are those of the mid-term dataset.

## 2. The Part B training pairs

| | |
|---|---|
| Hindi side | the Part A audio, unchanged |
| English text | the dataset's `en_text`, unchanged, sentence by sentence |
| English speech | Sarvam Bulbul text-to-speech: `bulbul:v3`, speaker `shubh`, `language_code` `en-IN`, 24 kHz, pace 1.0, temperature 0.6; one clip per sentence, 71,747 clips |
| English word times | forced alignment of each clip to its own text (`pairs/english_aligner/`; models in section 3) |
| Placement | each English sentence starts 3.0 to 4.5 s after its Hindi sentence starts (pair set A; B: 2.0 to 3.5 s; D: 4.5 to 6.0 s), never overlapping the previous one |
| Pairs | 18,973 per set; 18,968 trained on |
| Held out | 943 records: every record of 79 speakers. 438 are the validation clips, 415 the test clips |

`pair_manifests/` lists every pair: Part A record id, target text, Bulbul settings, the SHA-256 of each Bulbul
clip, where each sentence was placed and every word's times. GRPO, the second training stage, uses no English
audio: only the Hindi audio and the reference English text of the same training records.

Nothing outside the Part A dataset was used for training: no other speech, no other text, no augmentation.

## 3. Open-weight models

| Model | Licence (as stated on its page) | Used for |
|---|---|---|
| Sarvam's base checkpoint (a fine-tune of `kyutai/hibiki-zero-3b-pytorch-bf16`), with Hibiki-Zero's config, Mimi codec and tokenizer | CC BY-NC-SA 4.0 | the model that is fine-tuned; Mimi also encodes the training audio |
| `sarvamai/sarvam-translate` (revision `e0a7a6bc`), 4-bit | GPL-3.0 | first English of the stitched clips |
| `ai4bharat/indictrans2-indic-en-1B` (revision `ac3daf0e`) | MIT | fallback translator: single lines of 6 delivered records |
| MMS forced-alignment model (`torchaudio.pipelines.MMS_FA`) | CC BY-NC 4.0 | Hindi word alignment (Part A); English word alignment (Part B) |
| wav2vec 2.0 Large, LibriSpeech 960 h (`torchaudio.pipelines.WAV2VEC2_ASR_LARGE_LV60K_960H`) | MIT | second English word aligner, fused with MMS, and the transcript check of the Bulbul clips |
| `Harveenchadha/vakyansh-wav2vec2-hindi-him-4200` | MIT | second Hindi word aligner, fused with MMS |
| `ai4bharat/indic-conformer-600m-multilingual` | MIT | transcript check: does the audio say what the transcript says |
| `ai4bharat/Cadence` | MIT | sentence punctuation of transcripts that come without it |
| Silero VAD | MIT | speech / silence measurement when choosing chunks to stitch |
| `speechbrain/spkrec-ecapa-voxceleb` | Apache-2.0 | one-speaker check when stitching chunks |
| Whisper large-v3 through faster-whisper (`Systran/faster-whisper-large-v3`) | MIT (OpenAI's weights: Apache-2.0) | **scoring only**: transcribes the model's English output. Not part of the system and not used to make any data |

Code libraries: `moshi` 0.2.13 (MIT) and `hibiki-zero` 0.0.4 (MIT) by Kyutai for the model, PyTorch 2.9.1 for
training; `data_pipeline/requirements.txt` pins the Part A libraries.

## 4. Closed or paid APIs

| API | Used for | Where declared |
|---|---|---|
| Sarvam **Bulbul v3** text-to-speech | all English target audio of the training pairs, with the settings in section 2, as the problem statement requires | every row of the pair manifests |
| Sarvam **speech-to-text** (`saaras:v4`) | a test of the Bulbul settings before the run: 240 test clips were transcribed to compare paces and temperatures. Not used to make or select any training data | `pairs/bulbul/README.md` |
| **Claude Sonnet 4.5** (Anthropic) | translating again the lines of 15,607 records whose machine English was found wrong in the manual reading | those records' `translation_method`; `data_pipeline/final_english/README.md` |
| **Claude Opus 5.5** (Anthropic) | writing the Hindi and Hinglish phrasings of the 432 scenario packs from which the team's recording scripts are generated. The English of the scripts was written and checked by the team | `data_pipeline/script_generator/README.md` |

No closed model is in the submitted system, and none was used to produce or select the model's outputs.

## 5. Consent and privacy

The 55 speakers of the team recordings read scripted text and gave written consent for this use. The scripts are generated from pre-written
scenarios whose names, places and organisations are invented, so nothing in the recordings identifies a real
person. Speaker ids are anonymous.
