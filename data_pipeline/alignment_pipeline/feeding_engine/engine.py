# Feed every clip through the pipeline and write the dataset.
#
#     python -m feeding_engine --data data --out out/parta
#
# Per clip:
#   preprocessor   recording -> 24 kHz WAV (+16 kHz copy); transcript -> Hindi sentences
#   wordalignment  both models' posteriors -> digit readings -> word spans -> fused times
#   generator      record + QA flags + validation -> manifest / excluded / qa, TextGrid
import argparse
import json
import os
import sys
import time
from dataclasses import dataclass

from feeding_engine.ingest import ClipInput, discover, load_speaker_map
from generator.qa import DEFAULT_EXCLUDE, MIN_SIMILARITY, TRANSCRIPT_RULE, clip_features, clip_flags
from generator.record import build_record, sentences_with_times
from generator.review import review_items
from generator.textgrid import write_textgrid
from generator.validate import MAX_CLIP_S, validate_record
from generator.writers import RunOutputs
from preprocessor import audio
from preprocessor.numbers import digit_count_check
from preprocessor.text import has_figures, tokenize
from preprocessor.transcript import hindi_sentences, read_transcript
from wordalignment.aligner import CHECKERS, WordAligner
from wordalignment.fusion import PAD_END, PAD_START
from wordalignment.digit_reading import choose_readings

DEFAULT_CORPUS = "team recordings (scripted read speech by consenting speakers)"
DEFAULT_TRANSLATION_METHOD = "human: reference translation written with the script"


@dataclass
class Settings:
    data: str = "data"
    out: str = "out/parta"
    ids: list = None
    limit: int = None
    device: str = "cuda"
    tolerance: float = 0.08
    min_word_s: float = 0.02
    pad_start: float = PAD_START                 # word starts this much earlier, into free time (fusion rule 7)
    pad_end: float = PAD_END                     # word ends this much later, into free time
    asr_check: str = "indic_conformer"           # the ASR the transcript check compares with
    asr_piece_s: float = 15.0                    # the checker reads long clips in pieces this long
    min_asr_similarity: float = None             # None: the checker's own threshold (generator.qa)
    min_asr_density: float = TRANSCRIPT_RULE["min_density"]
    hindi_digit_margin: float = 0.05
    exclude_flags: tuple = DEFAULT_EXCLUDE
    speaker_map: str = "data/speakers.csv"
    corpus: str = DEFAULT_CORPUS
    reuse_audio: bool = False
    resume: bool = False                         # continue an interrupted run in the same out folder
    textgrids: bool = True


# One clip through every stage. Returns (record, qa).
def process_clip(clip: ClipInput, aligner: WordAligner, settings: Settings, speakers: dict):
    # --- preprocessor -------------------------------------------------------------
    transcript = read_transcript(clip.transcript_path)
    wav_rel = f"audio/{clip.clip_id}.wav"
    prepared = audio.prepare(clip.audio_path, os.path.join(settings.out, wav_rel), reuse=settings.reuse_audio)

    header = transcript.header
    source = _source(clip, transcript, prepared.duration, settings)
    if not transcript.has_speech:
        return _no_speech_clip(clip, transcript, prepared, source, aligner, settings, speakers)

    # --- wordalignment ------------------------------------------------------------
    # The aligners see the 16 kHz copy, but the times must fit the 24 kHz file.
    if transcript.segments:                      # stitched clip: each piece aligned on its own
        if any(has_figures(line) for line in transcript.hindi):
            raise ValueError("figures in a stitched clip; write the numbers as words in its transcript")
        readings, figure_readings = {}, []
        sentences, spelled_out = hindi_sentences(transcript, readings)
        words = [w for s in sentences for w in tokenize(s)]
        alignment = aligner.align_segments(prepared.samples_16k, words, transcript.segments, prepared.duration)
    else:
        posteriors = aligner.posteriors(prepared.samples_16k)
        readings, figure_readings = choose_readings(transcript, aligner, prepared.samples_16k, posteriors,
                                                    settings.hindi_digit_margin)
        sentences, spelled_out = hindi_sentences(transcript, readings)
        words = [w for s in sentences for w in tokenize(s)]
        alignment = aligner.align(prepared.samples_16k, words, posteriors, duration=prepared.duration)

    # --- generator ----------------------------------------------------------------
    record = build_record(
        clip.clip_id, wav_rel, prepared.duration, source,
        sentences_with_times(sentences, transcript.english, alignment.times),
        words, alignment.times,
        header.get("translation_method") or (DEFAULT_TRANSLATION_METHOD if transcript.english else "none"),
        speaker_id=header.get("speaker") or speakers.get(clip.clip_id),
    )
    full_text = " ".join(sentences)
    features = clip_features(full_text, alignment)
    stats = audio.audio_stats(prepared.samples, audio.TARGET_SR)
    digit_counts = [digit_count_check(h, g) for h, g in zip(transcript.hindi, transcript.hinglish)]
    min_similarity = settings.min_asr_similarity or MIN_SIMILARITY[alignment.asr_model]
    flags = clip_flags(features, alignment, stats, figure_readings, digit_counts, prepared.duration,
                       has_translation=bool(transcript.english),
                       rule={"min_hindi_sim": min_similarity, "min_density": settings.min_asr_density},
                       max_clip_s=MAX_CLIP_S)
    if header.get("translation_issues"):             # a machine translation that failed its checks
        flags.append("translation_issues")
    if header.get("translation_unclear"):            # the translator was unsure of a word
        flags.append("translation_unclear")
    problems = validate_record(record, settings.out)
    qa = {
        "id": clip.clip_id, "title": header.get("title"), "duration": prepared.duration,
        "n_sentences": len(sentences), "n_words": len(words),
        "flags": flags,
        "excluded_for": sorted(set(settings.exclude_flags) & set(flags)) + (["validation"] if problems else []),
        "validation_problems": problems,
        "transcript_check": {**features, "asr_model": alignment.asr_model, "min_hindi_sim": min_similarity},
        "asr_text": alignment.asr_text, "asr_roman": alignment.asr_roman,
        "review": review_items(words, alignment.times, prepared.duration, alignment.asr_text),
        "lines_spelled_out": [i for i, changed in enumerate(spelled_out) if changed],
        "figure_readings": figure_readings, "digit_counts": digit_counts,
        "alignment_stats": alignment.stats,
        "audio": {**stats, "source_peak": prepared.source_peak, "gain_db": prepared.gain_db},
        "aligners": {name: [None if s is None else {"start": round(s.start, 3), "end": round(s.end, 3),
                                                     "score": round(s.score, 3)} for s in spans]
                     for name, spans in alignment.spans.items()},
        "romanized": alignment.romanized,
        "word_flags": [{"i": i, "w": w, "flags": f} for i, (w, f) in enumerate(zip(words, alignment.word_flags)) if f],
        "header": header,
    }
    if settings.textgrids:
        _write_textgrid(settings.out, clip.clip_id, prepared.duration, words, alignment, record["sentences"])
    return record, qa


# source of the record: one entry for a whole recording, or one per stitched piece.
def _source(clip, transcript, duration, settings):
    header = transcript.header
    corpus = header.get("corpus", settings.corpus)
    if transcript.segments:
        pieces = [{"corpus": corpus, "source_file": seg["source_file"], "start": seg["source_start"],
                   "end": seg["source_end"], "synthetic": False} for seg in transcript.segments]
        return pieces if len(pieces) > 1 else pieces[0]          # one piece: a plain object, as in §5.2
    return {"corpus": corpus,
            "source_file": header.get("source_file") or os.path.relpath(clip.audio_path, settings.data).replace(os.sep, "/"),
            "start": 0.0, "end": duration, "synthetic": False}


# A clip with no transcribable speech (speech: none / unintelligible): empty sentences and
# hi_words, which Sarvam accepts. The checker still listens: if it hears clear speech in a
# clip marked "none", the clip is held back as unexpected_speech.
def _no_speech_clip(clip, transcript, prepared, source, aligner, settings, speakers):
    header = transcript.header
    record = build_record(clip.clip_id, f"audio/{clip.clip_id}.wav", prepared.duration, source, [], [], [],
                          header.get("translation_method") or "none (no speech)",
                          speaker_id=header.get("speaker") or speakers.get(clip.clip_id))
    asr_text = aligner.check_text(prepared.samples_16k)
    chars_per_s = round(len(asr_text.replace(" ", "")) / prepared.duration, 2) if prepared.duration else 0.0
    speech = header["speech"].lower()
    flags = [f"speech_{speech}"]
    if speech == "none" and chars_per_s >= settings.min_asr_density:
        flags.append("unexpected_speech")
    if prepared.duration > MAX_CLIP_S:
        flags.append("over_60s")
    problems = validate_record(record, settings.out)
    stats = audio.audio_stats(prepared.samples, audio.TARGET_SR)
    qa = {
        "id": clip.clip_id, "title": header.get("title"), "duration": prepared.duration, "n_sentences": 0, "n_words": 0,
        "flags": flags,
        "excluded_for": sorted(set(settings.exclude_flags) & set(flags)) + (["validation"] if problems else []),
        "validation_problems": problems,
        "transcript_check": {"chars_per_s": chars_per_s, "hindi_sim": None, "asr_model": aligner.checker_name},
        "asr_text": asr_text, "review": [], "word_flags": [], "alignment_stats": {"n_words": 0, "n_disagree": 0},
        "audio": {**stats, "source_peak": prepared.source_peak, "gain_db": prepared.gain_db},
        "header": header,
    }
    return record, qa


def _write_textgrid(out_dir, clip_id, duration, words, alignment, sentences):
    folder = os.path.join(out_dir, "textgrids")
    os.makedirs(folder, exist_ok=True)
    tiers = {"words": [(s, e, w) for w, (s, e) in zip(words, alignment.times)],
             "sentences": [(s["hi_start"], s["hi_end"], s["hi_text"]) for s in sentences]}
    for name, spans in alignment.spans.items():
        tiers[name] = [(x.start, x.end, w) for w, x in zip(words, spans) if x]
    write_textgrid(os.path.join(folder, f"{clip_id}.TextGrid"), duration, tiers)


# Process every clip of settings.data into settings.out. Pass an aligner to reuse loaded
# models across runs; progress_every > 1 prints one line per that many clips.
def run(settings: Settings, aligner: WordAligner = None, progress_every: int = 1):
    sys.stdout.reconfigure(encoding="utf-8")
    clips, problems = discover(settings.data, settings.ids)
    clips = clips[: settings.limit] if settings.limit else clips
    print(f"{len(clips)} clips to process")
    for kind, ids in problems.items():
        print(f"WARNING {kind}: {len(ids)} ({', '.join(ids[:10])}{' ...' if len(ids) > 10 else ''})")
    if not clips:
        return 0
    speakers = load_speaker_map(settings.speaker_map)

    if aligner is None:
        started = time.time()
        aligner = WordAligner(settings.device, settings.tolerance, settings.min_word_s,
                              checker=settings.asr_check, piece_s=settings.asr_piece_s,
                              pad_start=settings.pad_start, pad_end=settings.pad_end)
        print(f"models loaded in {time.time() - started:.0f}s on {aligner.device}")

    outputs, failures = RunOutputs(settings.out, resume=settings.resume), {}
    if outputs.done:
        clips = [clip for clip in clips if clip.clip_id not in outputs.done]
        print(f"resuming: {len(outputs.done)} clips already done, {len(clips)} left")
    started = time.time()
    try:
        for n, clip in enumerate(clips, 1):
            try:
                record, qa = process_clip(clip, aligner, settings, speakers)
            except Exception as e:                       # one bad clip must not stop the run
                failures[clip.clip_id] = f"{type(e).__name__}: {e}"
                print(f"[{n}/{len(clips)}] {clip.clip_id} FAILED {failures[clip.clip_id]}")
                continue
            outputs.add(record, qa)
            if n % progress_every and n != len(clips):
                continue
            held = f"  EXCLUDED: {','.join(qa['excluded_for'])}" if qa["excluded_for"] else ""
            sim = qa["transcript_check"]["hindi_sim"]
            print(f"[{n}/{len(clips)}] {clip.clip_id} {qa['duration']:.1f}s words={qa['n_words']} "
                  f"asr={'-' if sim is None else f'{sim:.2f}'} disagree={qa['alignment_stats']['n_disagree']} "
                  f"flags={','.join(qa['flags']) or '-'}{held}")
    finally:
        outputs.close()
        import soxr, torch, torchaudio, transformers          # noqa: E401  versions for the record
        stats = {
            "settings": {k: (list(v) if isinstance(v, tuple) else v) for k, v in vars(settings).items()},
            "records": outputs.kept, "excluded": outputs.excluded, "hours": round(outputs.hours, 3),
            "failures": failures, "input_problems": problems, "flag_counts": outputs.flag_counts,
            "seconds_per_clip": round((time.time() - started) / max(1, len(clips)), 2),
            "models": aligner.sources,
            "versions": {m.__name__: m.__version__ for m in (torch, torchaudio, transformers, soxr)},
        }
        outputs.write_stats(stats)
        print(json.dumps({k: stats[k] for k in ("records", "excluded", "hours", "flag_counts", "failures")},
                         ensure_ascii=False))
    return 1 if failures else 0


def parse_args(argv=None):
    p = argparse.ArgumentParser(prog="python -m feeding_engine",
                                description="Feed every clip through the pipeline and write the dataset.",
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    d = Settings()
    p.add_argument("--data", default=d.data, help="folder holding audio/ and transcript/")
    p.add_argument("--out", default=d.out)
    p.add_argument("--ids", nargs="*", help="only these clip ids")
    p.add_argument("--limit", type=int, help="stop after this many clips")
    p.add_argument("--device", default=d.device)
    p.add_argument("--tolerance", type=float, default=d.tolerance, help="aligner agreement tolerance, seconds")
    p.add_argument("--min-word-s", type=float, default=d.min_word_s)
    p.add_argument("--pad-start", type=float, default=d.pad_start,
                   help=f"seconds every word start moves earlier, into free time (default {PAD_START}; 0: off)")
    p.add_argument("--pad-end", type=float, default=d.pad_end,
                   help=f"seconds every word end moves later, into free time (default {PAD_END}; 0: off)")
    p.add_argument("--asr-check", choices=CHECKERS, default=d.asr_check,
                   help="ASR for the transcript check: indic_conformer (default) or hindi_w2v2 (older, weaker)")
    p.add_argument("--asr-piece-s", type=float, default=d.asr_piece_s,
                   help="the checker reads long clips in pieces of at most this many seconds, cut at pauses")
    p.add_argument("--min-asr-similarity", type=float, default=d.min_asr_similarity,
                   help="ASR similarity below which a clip is flagged asr_mismatch "
                        f"(default: {MIN_SIMILARITY['indic_conformer']} for indic_conformer, "
                        f"{MIN_SIMILARITY['hindi_w2v2']} for hindi_w2v2)")
    p.add_argument("--min-asr-density", type=float, default=d.min_asr_density,
                   help="ASR characters per second below which the ASR is considered failed")
    p.add_argument("--hindi-digit-margin", type=float, default=d.hindi_digit_margin,
                   help="Hindi digit names are used only if they score this much higher than English ones")
    p.add_argument("--exclude-flags", nargs="*", default=list(d.exclude_flags),
                   help="records with any of these flags go to excluded.jsonl")
    p.add_argument("--speaker-map", default=d.speaker_map, help="CSV 'clip id,speaker id'")
    p.add_argument("--corpus", default=d.corpus, help="source.corpus when the transcript header has none")
    p.add_argument("--reuse-audio", action="store_true", help="keep WAVs already converted in <out>/audio")
    p.add_argument("--resume", action="store_true",
                   help="continue an interrupted run in <out>: clips already written there are skipped")
    p.add_argument("--no-textgrids", dest="textgrids", action="store_false")
    return Settings(**vars(p.parse_args(argv)))


def main(argv=None):
    sys.exit(run(parse_args(argv)))
