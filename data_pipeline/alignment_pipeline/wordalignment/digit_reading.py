# Did the speaker read each number with English or Hindi digit names?
#
# For every figure run in the transcript, both spoken forms are aligned against
# the Hindi model's posteriors and the mean score of the run's words compared.
# Hindi names win only when they score clearly higher (margin), because English
# names are what the recording instructions ask for.
from preprocessor.numbers import figure_runs, run_word_span
from preprocessor.text import tokenize
from preprocessor.transcript import hindi_sentences


# Returns ({line index: ["en"|"hi" per figure run]}, [details per run]).
def choose_readings(transcript, aligner, wave_16k, posteriors, margin=0.05):
    runs = [(line_no, run_no, figure)
            for line_no, line in enumerate(transcript.hindi)
            for run_no, (_, _, figure) in enumerate(figure_runs(line))]
    if not any(any(c.isdigit() for c in figure) for _, _, figure in runs):
        return {}, []

    hindi_model = aligner.hindi
    log_probs = posteriors[hindi_model.name]
    score = {}
    for reading in ("en", "hi"):
        readings = {i: [reading] * len(figure_runs(line)) for i, line in enumerate(transcript.hindi)}
        sentences, _ = hindi_sentences(transcript, readings)
        words_per_line = [tokenize(s) for s in sentences]
        spans = hindi_model.align(wave_16k, [w for ws in words_per_line for w in ws], log_probs)
        line_start = [sum(len(ws) for ws in words_per_line[:i]) for i in range(len(words_per_line))]
        for line_no, run_no, _ in runs:
            first, count = run_word_span(transcript.hindi[line_no], run_no, readings[line_no])
            run_spans = spans[line_start[line_no] + first: line_start[line_no] + first + count]
            score[line_no, run_no, reading] = sum(s.score for s in run_spans if s) / max(1, len(run_spans))

    chosen, details = {}, []
    for line_no, run_no, figure in runs:
        en, hi = score[line_no, run_no, "en"], score[line_no, run_no, "hi"]
        pick = "hi" if any(c.isdigit() for c in figure) and hi > en + margin else "en"
        chosen.setdefault(line_no, []).append(pick)
        details.append({"line": line_no, "run": run_no, "text": figure,
                        "en_score": round(en, 3), "hi_score": round(hi, 3), "chosen": pick})
    return chosen, details
