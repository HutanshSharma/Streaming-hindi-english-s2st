# Speaker scripts: 3,600 unique Hindi recording scripts

This folder generates the scripts the team's speakers read aloud for the recorded part of the dataset: 3,600 short,
one-sided phone calls in Hindi, each with the same lines in Hinglish and in English.

The `out/` folder described below is not shipped: it is the generator's output and is rebuilt byte for byte by

```bash
python generate.py --total 3600 --max-repeat 1 --min-sec 40 --max-sec 51    # about an hour: every draw is checked against all others
python make_batches.py
```

What was actually recorded, corrected by hand to what the speakers said, is the `hi` and `en` text of
`sources/recordings/transcripts.jsonl` in the dataset, which is what the alignment pipeline reads.

Every script comes in three parallel versions:

| version | file | what it is |
| --- | --- | --- |
| Hindi | `out/scripts_hi.txt` | Devanagari, written the way it is spoken, IndicVoices Level 1 |
| Hinglish | `out/scripts_rom.txt` | the same words in Latin script, for speakers who read it faster |
| English | `out/scripts_en.txt` | sentence-aligned reference translation, written and checked by hand, for `en_text` |

`out/scripts.jsonl` has all three together, one record per script.
`out/sheets/sheet_NNN.md` are printable recording sheets, 20 scripts each.
`out/batches/batch_NNN.txt` are the 60 files that go out to speakers, one each.
`out/index.csv` is the session tracker, with blank `speaker_code` and
`recorded_on` columns to fill in as you record;
`out/batches/batches.csv` tracks which batch went to which speaker, and
`out/batches/script_batch.csv` says which batch every script id is in.

## What is in a script

Each script is one side of a plausible phone call (a complaint, a booking, a
query), spoken by one person, 6 to 8 sentences long. Every script carries the
things the test audio is scored on: names, places, organisations, amounts in
rupees and lakh, digit strings read out, dates, times, a negation, a condition,
and a self-correction ("बयालीस नहीं, चवालीस लाख").

432 scenarios, 1 to 14 scripts each and 9 at the median. All names, numbers and
organisations are invented, so nothing in the recordings identifies a real
person or company.

## How the sentences were written

The 432 scenarios in `packs/` hold 9,387 phrasings. Their Hindi and Hinglish lines were generated with a
language model, Claude Opus 5.5, which the problem statement allows for building data when declared: that many
scenarios could not be written out by hand. The English lines do not come from a model. Model
translations were not accurate enough, so the team wrote the English translations and checked them by hand. The
generator itself uses no model: it only fills in the facts and picks among the pre-written phrasings.

## How uniqueness works

Every sentence is written out in advance, in the packs. The program never invents language: it
fills in the facts (names, amounts, dates, codes) and chooses which pre-written
phrasing goes where. The facts are drawn **together**, so the facts inside one
script agree with each other: a total really is the rate times the quantity, the
figure a speaker corrects themselves on is close enough to the first to be a
believable slip, and the second date in a complaint falls after the first.

Four rules are enforced while generating, and checked afterwards:

1. **No sentence is ever repeated**, not once in the whole corpus. Every
   pre-written sentence carries at least one fact wide enough that no two
   fillings collide, and the generator refuses any draw that would reuse a
   sentence.
2. **No two scripts are alike**, as whole scripts and sentence by sentence.
3. **No two scripts of one scenario read alike.** Not repeating a sentence is
   not the same as not sounding the same: two scripts can keep every sentence
   and change only the amounts. So a draw is also refused if it opens on words
   another script of that scenario has already used, keeps the same lines with
   the same phrasing on each, or shares more than 20 % of its wording (measured
   as word five-gram overlap) with one of them. That limit is eased in steps,
   to 35 % at most, only when a scenario runs out of draws that pass.
   `near_duplicates.py` measures what is left; the figures are under
   Verification.
4. **No fact is read out three times in one script.** A speaker may repeat an
   account number once; a third time in forty seconds is stacking, not speech.

### Openers

A corpus where every script opens on "नमस्ते" teaches the model that calls begin
that way. Each scenario has four pre-written openers, two of which start on the
problem, the reference number or the speaker's own name instead of a greeting.
The greeting in the other two is itself a slot, drawn per script from ten
(नमस्ते, नमस्कार, जी नमस्ते, नमस्ते जी, हाँ जी नमस्ते, सुनिए, जी सुनिए, देखिए, हैलो,
राम राम जी), so 429 of the 432 scenarios have **twenty ways of opening on a
greeting** and twenty-two in all. The generator will not let a scenario reuse
an opening while it has one to spare, counting the phrasing and not the words:
two scripts opening on the same sentence with a different name in it are the
same opening. The result:

| | |
| --- | --- |
| opens with a greeting | 62 % of scripts |
| opens some other way | 38 % |
| distinct opening words | 235 |
| distinct openings used | 3,533 across 3,600 scripts |
| distinct first sentences | 3600 of 3600 |
| one opening reused inside a scenario | 1.13 times on average, **2 at worst**; 377 of 432 scenarios open every script differently |

## Length

The duration model counts Devanagari aksharas and adds pauses.

| reader | range |
| --- | --- |
| slow, 4.7 syl/s | 45.9 – 58.9 s |
| normal, 5.5 syl/s | **40.0 – 51.0 s**, mean 46.2 s |
| fast, 6.3 syl/s | 35.4 – 45.4 s |

So every script stays under the 60 s clip limit across that whole span, and
a normal speaker lands in the 40–51 s band.

## Checking the output

Once the two commands at the top have written `out/`, the checkers run on it:

```bash
python validate.py                         # checks the rules above
python near_duplicates.py                  # how much any two scripts share
python diversity.py                        # what the corpus contains
python check_romanisation.py               # the Hinglish against the Hindi
python check_translation.py --corpus       # the three versions against each other
```

`check_romanisation.py` checks that the Hinglish really is the Hindi in Latin
letters: the facts in the same order, the same word count, the same commas and
ending, and every word sounding like its Devanagari counterpart. It transliterates
the Hindi to compare, and folds together the sounds English and Hindi spell
differently (f/ph, v/w, j/z), because loanwords like फ़ोन are spelled "phone"
in the Hinglish rather than transliterated.

`near_duplicates.py` measures word five-gram overlap between every pair of
scripts and prints the closest ones, so "no two scripts are similar" is a
measured claim rather than a hope. Scripts of one scenario sit higher than
scripts of different scenarios by construction; what matters is that nothing
approaches 1.0 and that the top of the list is not a handful of scenarios.

`diversity.py` reports what the corpus actually contains: distinct sentences,
word types, n-grams, sentence plans, opening words and entity values, so the
claim of variety can be checked rather than taken on trust.

`check_translation.py` reads the three versions of every pre-written sentence
side by side and flags the mismatches that can be told apart by rule: a question
mark on one side only, a negation or a self-correction that survives in one
language but not the other, and clauses dropped in translation. It deliberately
does not check conditions, because Hindi "तो" is both "then" and a bare
emphatic particle and the rule cannot tell them apart.

`validate.py` fails if any sentence repeats. It also checks that no Hindi
sentence contains a digit, that every one ends in `।`, `?` or `!`, that the
three versions are aligned sentence for sentence and none contains an unfilled
slot, that no Devanagari leaks into the Latin-script versions, that every id
and every script is unique, and that no script can run past 60 s or under 10 s.

Useful flags of `generate.py`: `--rate` (syllables per second), `--min-sec` /
`--max-sec` (the target window), `--max-repeat` (how often one sentence may
recur; the default is 20, and the corpus was built with 1), `--max-overlap`
(how much wording two scripts of one scenario may share; 0.20 by default).

## Layout

```
hindi_num.py            numbers, amounts, dates, times and digit strings in all three forms
entities.py             name, place and organisation pools (all invented)
slots.py                the per-script fact draws, including the internal consistency
engine.py               scenario structure, duration model, rendering, checks
packs/                  the 432 scenarios, grouped by domain
generate.py             builds the corpus
make_batches.py         deals the scripts into the 60 files that go out to speakers
validate.py             checks the corpus against the rules
near_duplicates.py      measures how much wording any two scripts share
diversity.py            reports how varied the corpus is
check_romanisation.py   checks the Hinglish against the Hindi
check_translation.py    checks the three versions against each other
```

## How the batches are dealt out

A batch is meant for one speaker, so whatever shares a batch mostly shares a voice. The
scripts are numbered by scenario, so batches of consecutive ids would have put
all eight to fourteen scripts of a scenario in one person's batch and taught
the model that this subject sounds like this person. The scripts of each
scenario are therefore dealt into *different* batches:

| | |
| --- | --- |
| batches | 60, exactly 60 scripts each, about 46 minutes of audio |
| subjects in a batch | **60 of 60 different**: no batch holds two scripts of one scenario |
| speakers per subject | as many as the scenario has scripts, up to 14 |
| order inside a batch | shuffled, so one subject does not follow another of its kind |

`make_batches.py --order id` or `--order scenario` groups the scripts by id or
by scenario instead, if a speaker ever has to take one subject deliberately.

In the recordings a few batches were shared by two speakers and a few speakers
read more than one batch. The dataset's `speaker_id` therefore identifies the
person, not the batch: the team recordings have 55 speakers.

## Verification

Every figure below comes from the checkers in this directory, run on the corpus
in `out/` after regenerating it.

| | |
| --- | --- |
| scripts | 3600, 1-14 per scenario over 432 scenarios, all 3600 distinct |
| sentences | 27,179, **every one distinct** |
| last sentences | 3600 distinct |
| Hindi vocabulary | 6,247 word types over 400k tokens, 22 % of them said only once |
| distinct 5-grams | 67.7 % of all 5-grams |
| sentence plans | 3,598 distinct (1.00 scripts per plan; 0.1 % share one) |
| closest two scripts | 0.24 five-gram overlap within a scenario, 0.08 across scenarios |
| a sentence repeated inside one script | 0 |
| a fact read out three or more times in one script | 0 |
| entity values | 2,449 person names, 755 rupee amounts, 251 dates |
| pre-written phrasings | 9,387, each used 2.9 times on average |
| Hinglish against Hindi | 0 templates flagged, 0 sentences of 27,179 |
| Hindi against English | 40 templates flagged, all checked by hand and sound |
| reproducibility | same code, byte-identical corpus |

The forty translation flags are the checker's blind spots, not errors: Hindi
marks a correction with a bare "नहीं" where English writes "no", puts the
negation on a different word ("कोई न कोई रहता है" against "somebody is always at
home"), and says "मना कर दिया" where English says "refused". Each was read and
confirmed.
