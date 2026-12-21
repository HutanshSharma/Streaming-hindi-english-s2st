# The dataset manifest record.
#
#     {"id", "audio", "duration", "speaker_id"?,
#      "source": {corpus, source_file, start, end, synthetic} or a list of them (a stitched clip),
#      "sentences": [{hi_text, hi_start, hi_end, en_text}], "hi_words": [{w, start, end}],
#      "translation_method"}
#
# speaker_id is optional in the schema and is left out when unknown, rather than guessed.
from preprocessor.text import tokenize


# Sentence start = its first word's start, end = its last word's end, so sentence and
# word times can never contradict each other. english_sentences may be empty.
def sentences_with_times(hindi_sentences, english_sentences, times):
    sentences, first = [], 0
    for i, text in enumerate(hindi_sentences):
        n = len(tokenize(text))
        span = times[first:first + n]
        first += n
        sentences.append({"hi_text": text,
                          "hi_start": span[0][0] if span else 0.0,
                          "hi_end": span[-1][1] if span else 0.0,
                          "en_text": english_sentences[i].strip() if english_sentences else ""})
    return sentences


def build_record(clip_id, audio, duration, source, sentences, words, times, translation_method, speaker_id=None):
    record = {"id": clip_id, "audio": audio, "duration": round(duration, 3)}
    if speaker_id:
        record["speaker_id"] = speaker_id
    record.update({
        "source": source,
        "sentences": sentences,
        "hi_words": [{"w": w, "start": s, "end": e} for w, (s, e) in zip(words, times)],
        "translation_method": translation_method,
    })
    return record
