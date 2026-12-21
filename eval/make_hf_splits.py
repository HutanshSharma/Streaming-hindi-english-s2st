"""Write the train / validation / test split files of the Hugging Face dataset repository.

    python eval/make_hf_splits.py --manifest <dataset>/manifest.jsonl --out <folder>
        [--pairs pair_manifests/A/pairs_manifest.jsonl.gz]

Each split file holds the manifest's own lines, copied byte for byte, so every record in a split is exactly the
record in manifest.jsonl. The splits come from the lists written by eval/make_split.py:

    validation.jsonl      eval/validation.txt (438 records)
    test.jsonl            eval/test.txt (415 records)
    held_out_other.jsonl  the rest of eval/held_out.txt: records of held-out speakers shorter than 10 s,
                          neither scored nor trained on (90 records)
    train.jsonl           every other record (18,973): the records the training pairs were built from

The script stops if the four splits overlap, miss a record, share a speaker between train and the held-out
splits, or (with --pairs) if train differs from the records of the pair manifest. Standard library only.
"""
import argparse
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def ids(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--pairs", help="pair manifest (.jsonl or .jsonl.gz) whose records must equal train")
    a = ap.parse_args()

    val, test, held = ids("validation.txt"), ids("test.txt"), ids("held_out.txt")
    for name, lst in (("validation", val), ("test", test), ("held_out", held)):
        assert len(lst) == len(set(lst)), f"{name}.txt repeats a record"
    assert set(val) <= set(held) and set(test) <= set(held), "validation or test outside held_out.txt"
    assert not set(val) & set(test), "validation and test overlap"
    other = set(held) - set(val) - set(test)

    lines, rows = {}, {}
    with open(a.manifest, "rb") as f:
        for raw in f:
            if not raw.strip():
                continue
            r = json.loads(raw)
            assert r["id"] not in lines, f"manifest repeats {r['id']}"
            lines[r["id"]] = raw if raw.endswith(b"\n") else raw + b"\n"
            rows[r["id"]] = (r["speaker_id"], r["duration"])
    missing = set(held) - set(lines)
    assert not missing, f"{len(missing)} held-out records are not in the manifest"

    split_of = {i: "train" for i in lines}
    for i in val:
        split_of[i] = "validation"
    for i in test:
        split_of[i] = "test"
    for i in other:
        split_of[i] = "held_out_other"

    names = ("train", "validation", "test", "held_out_other")
    os.makedirs(a.out, exist_ok=True)
    out = {n: open(os.path.join(a.out, n + ".jsonl"), "wb") for n in names}
    for i, raw in lines.items():  # manifest order
        out[split_of[i]].write(raw)
    for f in out.values():
        f.close()

    members = {n: [i for i in lines if split_of[i] == n] for n in names}
    assert sum(len(m) for m in members.values()) == len(lines)
    train_spk = {rows[i][0] for i in members["train"]}
    held_spk = {rows[i][0] for n in names[1:] for i in members[n]}
    assert not train_spk & held_spk, f"{len(train_spk & held_spk)} speakers are in train and in a held-out split"
    if a.pairs:
        op = gzip.open if a.pairs.endswith(".gz") else open
        with op(a.pairs, "rt", encoding="utf-8") as f:
            pair_ids = {json.loads(l)["record_id"] for l in f if l.strip()}
        assert pair_ids == set(members["train"]), "train differs from the records of the pair manifest"
        print(f"train equals the {len(pair_ids)} records of {os.path.basename(a.pairs)}")

    print(f"{'split':<16}{'records':>8}{'hours':>9}{'speakers':>10}")
    for n in names:
        m = members[n]
        hours = sum(rows[i][1] for i in m) / 3600
        print(f"{n:<16}{len(m):>8}{hours:>9.2f}{len({rows[i][0] for i in m}):>10}")
    print(f"{'all':<16}{len(lines):>8}{sum(d for _, d in rows.values()) / 3600:>9.2f}{len({s for s, _ in rows.values()}):>10}")
    print("speakers shared between train and the held-out splits: 0")


if __name__ == "__main__":
    sys.exit(main())
