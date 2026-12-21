# What did not work, and what the model still gets wrong

## Runs that failed or were dropped

**GRPO run 1: nothing moved.** Learning rate 2e-6, the paper's reward. After 100 updates BLEU was 48.9 against 48.1 at
the start, and the lag was the same. Stopped at update 114 of 500.

**GRPO run 2: better quality, same lag.** Learning rate 1e-5, and more weight on the score of partial translations.
BLEU rose to 50.0, but the lag went from 4.96 s to 5.08 s. Stopped at update 109.

**Why, and the fix.** The paper compares what the model has said so far with the English of the Hindi sentences that
have already *finished*. Our sentences are long, so every word about the sentence still being spoken counted as
wrong. The model had little reason to speak early. We added to the reference the same share of the running sentence
as had been heard. In run 3 the lag fell to 4.11 s while BLEU rose to 50.3. That is the model we kept.

(These are quick scores on 64 validation clips, read from the model's text. They are not comparable with the test
scores in the README.)

**Placing the English earlier or later.** The delay used in the training pairs sets a direct trade-off:

| English placed after the Hindi sentence starts | Quick BLEU after 500 steps | Lag |
|---|---|---|
| 2.0 to 3.5 s | 39.7 | 3.75 s |
| **3.0 to 4.5 s (used)** | 42.2 | 4.91 s |
| 4.5 to 6.0 s | 47.3 | 6.32 s |

The latest placement scored best but was far too slow for live use. The earliest one, trained in full, was the
fastest model we made (2.46 s on the test clips) at 39.2 BLEU, 8 points below the final model.

**Junk in the text.** After GRPO, 28 of 438 validation clips had stray tokens in the middle of a sentence, some in
other scripts, and the voice tried to pronounce them. Sampling the text more conservatively (temperature 0.8 → 0.5,
top-k 250 → 25) cut this to 1 clip and also raised BLEU by 3 points.

## What the model still gets wrong

- **Names barely improved**, from 72.5 % to 77.0 %, and the error ranges overlap. The model's own text has 89.3 % of them right, so many are lost
  between its text and what the recogniser hears in its voice.
- **GRPO did not help names.** The supervised model had 79.4 % of names right, the final one 77.0 %, also within the
  error range.
- **About one phone, account or ID number in four is still wrong** somewhere.
- **It sometimes adds a "not"** that was never said: 44 times on the test clips, against 49 for the base model.
- **Questions did not improve**: 71.8 % against 72.9 % for the base model, within the margin of error.
- **It can speak when nobody has.** In the demo, 30 s of crowd noise produces one stray phrase.
- **Junk tokens are rare, not gone**: 1 of 415 test clips.

## Limits of the evidence

- The reference translations come from our own dataset, and the scorer is ours.
- Each full run was done once, with one training seed. Only the decoding seed was varied; it moved BLEU by at most 0.28.
- The demo clips are chosen examples. The test scores are the fair measure.
