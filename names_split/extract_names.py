"""Step 1 of the name split: every name word of the test references, as score.py counts it.

score.py has one pooled kind for names (every capitalised word of a reference sentence that does not
start the sentence). This script lists each of those words with the run of capitalised words around it
(its "phrase"), and records whether score.py finds it in each model's output: in the speech
(asr.jsonl) and in the model's own text stream (outputs.jsonl).

    python names_split/extract_names.py --score eval/score.py --eval <eval folder> \
        --manifest <training manifest.jsonl> --out names_split

Writes occurrences.jsonl and phrases.tsv (the unique phrases, which labels.py sorts into kinds).
The totals it prints must equal score.py's own: 896 name words; missed by base / supervised A / final
= 246 / 185 / 206.
"""
import argparse
import collections
import importlib.util
import json
import os
import re

RUNS = {"base": "base_test", "supA": "full_sft_A_test", "final": "grpo3_t05k25_test"}


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return {r["id"]: r for r in map(json.loads, filter(str.strip, f))}


def load_score(path):
    spec = importlib.util.spec_from_file_location("score", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def names_with_index(S, sentence):
    """The logic of score.reference_names, keeping the word index of each entity."""
    found = []
    text = sentence.replace("’", "'")
    raw = [(m.group(0), text[:m.start()].rstrip()[-1:]) for m in re.finditer(r"[A-Za-z][A-Za-z']*", text)]
    run = ""
    for k, (w, before) in enumerate(raw + [("", "")]):
        if len(w) == 1 and w.isupper() and w != "I":
            run += w
            continue
        if len(run) >= 2:
            found.append(("acronym", run.lower(), k, w))
        run = ""
        if k == 0 or not w or not w[0].isupper() or before in tuple(".?!;:\"“("):
            continue
        low = w.lower().removesuffix("'s")
        if low in S.NAME_STOP or low in S.UNITS or low in S.TEENS or low in S.TENS or low in S.SCALES or low in S.ORDINALS:
            continue
        if low in S.MONTHS or low in S.WEEKDAYS:
            found.append(("month or weekday", low, k, w))
        elif w.isupper() and len(w) >= 2:
            found.append(("acronym", low, k, w))
        elif len(low) >= 3:
            found.append(("name", low, k, w))
    assert [(a, b) for a, b, _, _ in found] == S.reference_names(sentence), "differs from score.py"
    return found, raw, text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--score", required=True, help="path of score.py")
    ap.add_argument("--eval", required=True, help="folder with the run folders base_test, full_sft_A_test, grpo3_t05k25_test")
    ap.add_argument("--manifest", required=True, help="manifest rows of the test records (the training manifest)")
    ap.add_argument("--out", default=os.path.dirname(os.path.abspath(__file__)))
    a = ap.parse_args()
    S = load_score(a.score)

    speech = {m: load_jsonl(os.path.join(a.eval, r, "asr.jsonl")) for m, r in RUNS.items()}
    text = {m: load_jsonl(os.path.join(a.eval, r, "outputs.jsonl")) for m, r in RUNS.items()}
    ids = set(speech["final"])
    man = {i: r for i, r in load_jsonl(a.manifest).items() if i in ids}
    assert len(man) == len(ids), "test records missing from the manifest"

    occ = []
    for rid, rec in sorted(man.items()):
        src = S.origin(rec)
        hyp_sp = {m: set(S.merge_letters(S.analyse(speech[m][rid]["asr_text"])[0])) for m in RUNS}
        hyp_tx = {m: set(S.merge_letters(S.analyse(text[m][rid]["text"])[0])) for m in RUNS}
        for si, s in enumerate(rec["sentences"]):
            found, raw, t = names_with_index(S, s["en_text"])
            spans = [(m.start(), m.end()) for m in re.finditer(r"[A-Za-z][A-Za-z']*", t)]
            ent = {k for kind, _, k, _ in found if kind in ("name", "acronym")}
            for kind, v, k, w in found:
                if kind != "name":
                    continue
                # phrase: neighbouring capitalised words with only spaces between them
                lo = k
                while lo - 1 >= 0 and lo - 1 in ent and t[spans[lo - 1][1]:spans[lo][0]].strip() == "":
                    lo -= 1
                hi = k
                while hi + 1 < len(spans) and hi + 1 in ent and t[spans[hi][1]:spans[hi + 1][0]].strip() == "":
                    hi += 1
                occ.append({"id": rid, "source": src, "sentence": si, "word": v,
                            "phrase": " ".join(raw[x][0] for x in range(lo, hi + 1)),
                            "context": s["en_text"][:220],
                            **{f"speech_{m}": S.name_found(v, hyp_sp[m], True) for m in RUNS},
                            **{f"text_{m}": S.name_found(v, hyp_tx[m], True) for m in RUNS}})

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "occurrences.jsonl"), "w", encoding="utf-8") as f:
        for o in occ:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    phrases = collections.OrderedDict()
    for o in occ:
        phrases.setdefault(o["phrase"], o["context"])
    with open(os.path.join(a.out, "phrases.tsv"), "w", encoding="utf-8") as f:
        for p_, c in phrases.items():
            f.write(f"{p_}\t{c}\n")
    print(f"name words: {len(occ)}; missed in the speech:",
          {m: sum(not o[f'speech_{m}'] for o in occ) for m in RUNS}, f"; unique phrases: {len(phrases)}")


if __name__ == "__main__":
    main()
