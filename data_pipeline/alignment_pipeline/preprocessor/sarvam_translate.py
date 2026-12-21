# Hindi -> English for a whole clip at a time, with Sarvam-Translate.
#
# The model is sarvamai/sarvam-translate (a Gemma-3 4B fine-tune for Indian languages, GPL-3.0),
# prompted as its model card says: the system line "Translate the text below to English." and
# the Hindi as the user message, greedy decoding.
#
# A trial on 80 real clips (50 from the 100 h build, 30 team recordings with human English)
# showed how it has to be used:
#
# - The whole clip in one prompt. With the other sentences in view it keeps the speaker and the
#   subject right where a single sentence leaves them open, and it reads dialect and rambling
#   speech far better than IndicTrans2 does.
# - Numbered lines. Each Hindi sentence goes in as "1. ...", "2. ..." and comes back the same way,
#   so the English lines up with the Hindi sentence by sentence (80 of 80 clips; with plain line
#   breaks only 68 of 80, because the model joins short lines).
# - Digit strings and amounts protected. Left alone it dropped digits from phone and ID numbers and
#   mistranslated spoken amounts, dialect ones most ("पान सौ" -> "a hundred"). Both go in as figures and
#   come back as English words (preprocessor.model_input).
# - Lines that fail a check are translated again on their own with beam search (RETRY_BEAMS), and the
#   version with fewer issues is kept. A blind check on 157 sentences found 9.6 % major errors before
#   these two changes (out/translation_check/report.md).
# - 4-bit weights (bitsandbytes NF4). On the human-translated clips 4-bit scored the same as
#   8-bit (chrF++ 61.5 and 61.1; IndicTrans2 58.2) and runs more than twice as fast; it needs
#   about 5 GB of GPU memory. The model must be loaded as bfloat16: in float16 it prints garbage.
#
# A clip whose numbered lines do not come back one to one is translated again one sentence at a
# time. Every line is checked afterwards by preprocessor.translation.issues, like any other
# machine translation.
import re
import time

import torch

from preprocessor.model_input import finish, prepare
from preprocessor.translation import issues

REPO = "sarvamai/sarvam-translate"
REVISION = "e0a7a6bc21665b568c0c624986d422f6d7f58326"
SYSTEM = "Translate the text below to English."
NUMBERED_RE = re.compile(r"^\s*(\d+)[.)]\s*(.*)$")
MAX_NEW_TOKENS = 1536                 # a 60 s clip is a few hundred words; more than this is a model stuck in a loop
SENTENCE_END = ".?!\"'"
RETRY_BEAMS = 4


class ClipTranslator:
    name = "sarvam-translate"

    def __init__(self, device="cuda", batch_size=8, bits=4):
        from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
        if not torch.cuda.is_available() or device != "cuda":
            raise RuntimeError("Sarvam-Translate needs a CUDA GPU (about 5 GB in 4-bit); "
                               "use --translator indictrans2 on a machine without one")
        if bits == 4:
            quantization = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                              bnb_4bit_compute_dtype=torch.bfloat16)
        elif bits == 8:
            quantization = BitsAndBytesConfig(load_in_8bit=True)
        elif bits == 16:
            quantization = None
        else:
            raise ValueError("bits must be 4, 8 or 16")
        self.batch_size = batch_size
        self.tokenizer = AutoTokenizer.from_pretrained(REPO, revision=REVISION)
        self.tokenizer.padding_side = "left"                 # a decoder continues from the end of the prompt
        self.model = AutoModelForCausalLM.from_pretrained(REPO, revision=REVISION, quantization_config=quantization,
                                                          device_map={"": 0}, torch_dtype=torch.bfloat16).eval()
        self.source = f"{REPO}@{REVISION}" + (f", {bits}-bit weights" if bits != 16 else "")
        self.tokens, self.seconds = 0, 0.0                   # generated so far, for speed reports

    # [(English text, finished)] for a list of prompts; finished is False when the model was
    # still writing at the token limit. beams > 1: beam search (fewer prompts per batch).
    def _generate(self, texts, beams=1):
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))        # similar lengths together
        out = [None] * len(texts)
        size = max(1, self.batch_size // beams)
        for b in range(0, len(order), size):
            ids = order[b:b + size]
            try:
                results = self._generate_batch([texts[i] for i in ids], beams)
            except torch.cuda.OutOfMemoryError:                              # very long clips: one at a time
                torch.cuda.empty_cache()
                results = [self._generate_batch([texts[i]], beams)[0] for i in ids]
            for i, result in zip(ids, results):
                out[i] = result
        return out

    def _generate_batch(self, texts, beams=1):
        messages = [[{"role": "system", "content": SYSTEM}, {"role": "user", "content": text}] for text in texts]
        encoded = self.tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=True, return_dict=True,
                                                     return_tensors="pt", padding=True).to(self.model.device)
        n_prompt = encoded["input_ids"].shape[1]
        limit = min(MAX_NEW_TOKENS, 2 * n_prompt + 64)
        started = time.time()
        with torch.no_grad():
            generated = self.model.generate(**encoded, max_new_tokens=limit, do_sample=False, top_k=None, top_p=None,
                                            num_beams=beams)
        self.seconds += time.time() - started
        results = []
        for row in generated:
            new = row[n_prompt:]
            n_real = int((new != self.tokenizer.pad_token_id).sum())
            self.tokens += n_real
            results.append((self.tokenizer.decode(new, skip_special_tokens=True).strip(), n_real < limit))
        return results

    # One English line: single spaces, protected digit strings and amounts back as words, a final mark.
    @staticmethod
    def _finish(hindi, english, protection):
        text = finish(english, protection)
        if text and text[-1] not in SENTENCE_END:
            text += "?" if hindi.rstrip().endswith("?") else "."
        return text

    # clips: [[Hindi sentence, ...], ...]. Returns one {"english": [...], "how", "raw", "input", "retried"}
    # per clip: how is "clip" (the numbered lines came back one to one) or "sentence"; input is what the
    # model was given per line; retried lists the lines a beam-search retry replaced.
    def translate_clips(self, clips):
        protected = [[prepare(s) for s in sentences] for sentences in clips]
        prompts = [protected[c][0][0] if len(protected[c]) == 1 else
                   "\n".join(f"{k}. {text}" for k, (text, _) in enumerate(protected[c], 1)) for c in range(len(clips))]
        results = [None] * len(clips)
        for c, (raw, finished) in enumerate(self._generate(prompts)):
            sentences, figures = clips[c], [f for _, f in protected[c]]
            if len(sentences) == 1:
                lines = [raw] if finished and raw else None
            else:
                found = [NUMBERED_RE.match(line) for line in raw.split("\n") if line.strip()]
                in_order = all(found) and [int(m.group(1)) for m in found] == list(range(1, len(sentences) + 1))
                lines = [m.group(2) for m in found] if finished and in_order and all(m.group(2).strip() for m in found) else None
            if lines:
                results[c] = {"english": [self._finish(h, e, f) for h, e, f in zip(sentences, lines, figures)],
                              "how": "clip", "raw": raw}
            else:
                results[c] = {"english": None, "how": "sentence", "raw": raw}
        again = [(c, k) for c in range(len(clips)) if results[c]["english"] is None for k in range(len(clips[c]))]
        retried = self._generate([protected[c][k][0] for c, k in again])
        for (c, k), (raw, _) in zip(again, retried):
            if results[c]["english"] is None:
                results[c]["english"] = [""] * len(clips[c])
            results[c]["english"][k] = self._finish(clips[c][k], raw, protected[c][k][1])
        for c in range(len(clips)):
            results[c]["input"] = [text for text, _ in protected[c]]
            results[c]["retried"] = []
        failing = [(c, k) for c in range(len(clips)) for k in range(len(clips[c]))
                   if issues(clips[c][k], results[c]["english"][k])]
        if failing:
            retried = self._generate([protected[c][k][0] for c, k in failing], beams=RETRY_BEAMS)
            for (c, k), (raw, finished) in zip(failing, retried):
                candidate = self._finish(clips[c][k], raw, protected[c][k][1]) if finished and raw.strip() else ""
                if candidate and len(issues(clips[c][k], candidate)) < len(issues(clips[c][k], results[c]["english"][k])):
                    results[c]["english"][k] = candidate
                    results[c]["retried"].append(k)
        return results

    @property
    def tokens_per_s(self):
        return self.tokens / self.seconds if self.seconds else 0.0
