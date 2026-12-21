# English target audio: Sarvam Bulbul v3

> **Public copy:** the test results in `data/` are not included. See [NOT_INCLUDED.md](../../NOT_INCLUDED.md).

The code that synthesised the English target audio of the training pairs: one Bulbul clip for every English
sentence (`en_text`) of the Part A dataset. Code only: the audio is Sarvam API output and is not in this
repository. `pair_manifests/inputs/bulbul_clips.jsonl.gz` lists every clip with its text, its settings, the API
request id and the SHA-256 of its audio.

| File | What it is |
|---|---|
| `bulbul_tts.py` | the synthesis script of the full run. Python 3.8+, standard library only |
| `mock_bulbul_server.py` | a local stand-in for the Bulbul API, used only by the tests (no key, no credits) |
| `test_bulbul_tts.py` | 69 checks of `bulbul_tts.py` against the mock server (all pass): settings sent, audio saved untouched, resume, retries, rate limits, stop on 402 and 403, the key never written anywhere |
| `resynth_tts.py` | synthesises a listed set of clips again, with the same text and settings |
| `bulbul_test.py`, `bulbul_temp_test.py` | the two tests that chose pace and temperature |
| `bulbul_analyze.py` | prints the figures of the two tests from their saved results. Standard library only, no API call, no key |
| `data/bulbul_test/pace_<pace>/results.csv` | the pace test's results: 10 sentences at each of six paces |
| `data/bulbul_temp_test/p<pace>_t<temperature>/*.json` | the temperature test's results: one file per clip (240) with the text, the `saaras:v4` transcript and the length |
| `bulbul_settings.json` | the request settings and the figures of the run, in one file |

## Settings (fixed in `bulbul_tts.py`)

| Setting | Value | |
|---|---|---|
| model | `bulbul:v3` | fixed by the problem statement |
| speaker | `shubh` | fixed by the problem statement |
| language_code | `en-IN` | fixed by the problem statement |
| speech_sample_rate | `24000` | fixed by the problem statement |
| pace | `1.0` | our choice |
| temperature | `0.6` | our choice |

`pitch`, `loudness`, `enable_preprocessing` and `dict_id` are not sent. Each sentence's text is sent exactly as
written in the manifest, one request per sentence to `https://api.sarvam.ai/text-to-speech`, and the returned
WAV bytes are saved as they arrive: no resampling, trimming or normalising. All 71,747 rows of the clip list
carry exactly these six values.

How pace and temperature were chosen:

- **Pace.** `bulbul_test.py` measured 3.06 words per second of audio at pace 0.8, 3.41 at 0.9, 3.93 at 1.0,
  4.27 at 1.1, 4.81 at 1.2 and 5.18 at 1.3. Even at 1.0 the English takes about two thirds of the time of its
  Hindi, so a faster pace was not needed; 0.9 and 1.0 went to the second test.
- **Temperature 0.6.** `bulbul_temp_test.py` (run on 24 November) made 240 clips (2 paces, 3 temperatures, 20
  lines, 2 takes) and transcribed each with Sarvam speech-to-text (`saaras:v4`), to compare the text with what was
  heard: 22 word edits over 4,872 words of the text (0.45 %), and no number word lost of 1,200. Per setting the
  edits are 1 to 6 of 812 words, and the order of the temperatures flips between the two paces, so temperature
  made no clear difference and the default 0.6 stayed. The edits come from the recogniser's transcript and were
  not checked by ear; some are the recogniser's own mistakes ("too" heard as "to", name spellings).
- **Pace 1.0.** It was steadier between takes than 0.9 (6.7 % against 9.7 % difference in length) and a line
  is 0.59 s shorter in the median. On 12 clips Bulbul spoke 4.42 words per voiced second at pace 1.0 and 3.92 at
  0.9; the base checkpoint spoke 4.34. That last comparison was measured on 24 November by a script that was
  not kept; `bulbul_analyze.py` prints every other figure here.

To print the figures again: `python bulbul_analyze.py` in this folder. It reads only the saved results under
`data/`. The 240 test clips themselves (Bulbul audio) are not in the repository.

## How to run

The API key is read from the environment variable `SARVAM_API_KEY`, or from a hidden prompt if it is not set
(`resynth_tts.py` and the two tests always prompt). It is never printed, logged or written to a file.

```
python bulbul_tts.py --manifest <dataset>/manifest.jsonl --out <output folder> --dry-run             # count only: no key, no requests
python bulbul_tts.py --manifest <dataset>/manifest.jsonl --out <output folder> --limit-records 50    # pilot
python bulbul_tts.py --manifest <dataset>/manifest.jsonl --out <output folder>                       # full run; the same line resumes it
python bulbul_tts.py --manifest <dataset>/manifest.jsonl --out <output folder> --summary             # totals only
python test_bulbul_tts.py                                                                            # the checks, against the mock server
```

Other options: `--rpm` (requests per minute, default 60), `--workers`, `--timeout`, `--listen N` (copy N random
clips for listening), `--allow-redo` (synthesise finished sentences again), `--max-consecutive-failures`
(default 25). Exit codes: 0 done, 1 some sentences failed, 2 stopped (402, 403 or too many failures in a row),
3 preflight failed, 130 interrupted.

Give `--manifest` and `--out`: the defaults inside the scripts are relative paths of the team's working folder.
`bulbul_test.py`, `bulbul_temp_test.py` and `resynth_tts.py` read their inputs from such relative paths too and
are kept as the record of what was run.

## Output

- `audio/<NNN>/<record id>_s<NN>_en.wav`: one clip per sentence, in the same buckets as the Hindi audio;
  `audio/017/rec-017490_s00_en.wav` is record rec-017490, sentence 0.
- `pairs.jsonl`: one line per clip with the record id, the sentence number, the target text, the Bulbul
  settings, the audio path, its length, its SHA-256, the API request id and the time. This is the per-pair
  evidence (record id, target text, Bulbul settings) asked for by gate G2.
- `failures.jsonl`, `flags.csv` (clips whose length or leading or trailing silence looks wrong: kept, and
  listed for listening), `summary.txt`.

A run is resumable: finished clips are verified by their SHA-256 and skipped, so a rerun never pays for a
sentence twice unless `--allow-redo` is given.

## The run behind the submitted model

| | |
|---|---|
| Input | the `en_text` of every sentence of the Part A dataset's `manifest.jsonl` |
| Sentences | 71,747 of 71,747 synthesised, 0 failed |
| Audio | 93.95 h (338,222 s), 24 kHz mono 16-bit WAV |
| Characters billed | 6,525,211 |
| Flagged for listening | 407 (402 long for their text, mostly lines of 1 to 10 characters such as "Oh."; 5 with more than 1 s of silence at an end) |

All 71,747 `target_text` values of the clip list equal the `en_text` of the same sentence in the delivered
manifest.

**Clips synthesised again.** The English aligner's transcript check (`pairs/english_aligner/`) recognises each
clip and compares what it hears with the clip's text. 76 clips that it heard very differently, or in which it
heard extra speech, were synthesised again with `resynth_tts.py`, and 14 of those a second time. The text and
the settings are the same; a new request gives a new take. The clip list holds the take that was used: a new
take for 74 clips (66 from the first round, 8 from the second), marked `take` and `replaces` with the reason,
and the original for the other 2. The rules that picked
the clips and the takes, and the new takes' alignments, are in `pairs/english_aligner/take_choice/`.


