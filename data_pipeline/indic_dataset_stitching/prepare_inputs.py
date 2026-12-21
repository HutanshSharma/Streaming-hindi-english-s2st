"""Step 0. Prepares the two small inputs plan.py needs from the locally downloaded corpora. Run once before plan.py.

  archive/iv_row_groups.json   rows per parquet row group of every IndicVoices Hindi train shard (fetch.py reads
                               chunks by row group, so plan.py records which group holds each chunk)
  archive/hiacc_meta/          the HiACC adult metadata and transcripts, copied out of the HiACC zip

If archive/iv_row_groups.reference.json is present (the layout of the shards the published build used), the local
shards are checked against it: a mismatch means a different IndicVoices revision, so the plan would not reproduce.
Needs ENGINE_IV_MOUNT and ENGINE_HIACC_ZIP; see README.md.
Usage: python prepare_inputs.py
"""
import glob
import json
import os
import sys
import zipfile

import pyarrow.parquet as pq

import config as C

HIACC_FILES = [
    "Corpus/readme.txt",
    "Corpus/adult/metadata/sentence_stats.csv",
    "Corpus/adult/metadata/speaker_info.csv",
    "Corpus/adult/annotations/code_switched_labels.json",
    "Corpus/adult/transcription/combined_output_changed_train_output.txt",
    "Corpus/adult/transcription/combined_output_changed_val_output.txt",
    "Corpus/adult/transcription/combined_output_changed_test_output.txt",
]


def row_groups():
    # read from the full audio shards: fetch.py reads those by row group, and metadata-only copies of the shards
    # (ENGINE_IV_META) may be laid out in different row groups
    if not C.IV_MOUNT:
        sys.exit("set ENGINE_IV_MOUNT to the folder with the IndicVoices Hindi train-*.parquet shards")
    shards = sorted(glob.glob(os.path.join(C.IV_MOUNT, "train-*.parquet")))
    if not shards:
        sys.exit(f"no train-*.parquet in {C.IV_MOUNT}")
    sizes = {}
    for f in shards:
        md = pq.ParquetFile(f).metadata
        sizes[os.path.basename(f)] = [md.row_group(i).num_rows for i in range(md.num_row_groups)]
    ref = os.path.join(C.ARCHIVE, "iv_row_groups.reference.json")
    if os.path.exists(ref):
        want = json.load(open(ref, encoding="utf8"))
        diff = sorted(k for k in set(want) | set(sizes) if want.get(k) != sizes.get(k))
        if diff:
            sys.exit(f"local shards differ from the reference layout in {len(diff)} shards (e.g. {diff[:3]}): "
                     f"download the revision named in config.IV_CORPUS")
    os.makedirs(C.ARCHIVE, exist_ok=True)
    with open(os.path.join(C.ARCHIVE, "iv_row_groups.json"), "w", encoding="utf8") as f:
        json.dump(sizes, f)
    print(f"iv_row_groups.json: {len(sizes)} shards, {sum(map(sum, sizes.values()))} rows")


def hiacc_meta():
    if not C.HIACC_ZIP:
        sys.exit("set ENGINE_HIACC_ZIP to the HiACC corpus zip")
    os.makedirs(C.HIACC_META, exist_ok=True)
    with zipfile.ZipFile(C.HIACC_ZIP) as z:
        names = set(z.namelist())
        missing = [n for n in HIACC_FILES if n not in names]
        if missing:
            sys.exit(f"HiACC zip lacks {missing}")
        for n in HIACC_FILES:
            with open(os.path.join(C.HIACC_META, n.replace("/", "__")), "wb") as f:
                f.write(z.read(n))
    print(f"hiacc_meta: {len(HIACC_FILES)} files")


if __name__ == "__main__":
    row_groups()
    hiacc_meta()
