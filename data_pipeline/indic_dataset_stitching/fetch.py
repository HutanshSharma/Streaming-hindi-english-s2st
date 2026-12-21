"""Step 2 of 5. Copies only the planned chunks into work/chunks. Safe to rerun; finished chunks are skipped.

    python fetch.py                                # from the local corpora (ENGINE_IV_MOUNT, ENGINE_HIACC_ZIP)
    python fetch.py --from-dataset <dataset>       # from a delivered dataset's sources/ folder (see from_dataset)
"""
import hashlib
import json
import os
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor

import pyarrow.parquet as pq

import config as C


def key(path):
    return hashlib.sha1(path.encode("utf8")).hexdigest()


def chunk_file(path):
    return os.path.join(C.CHUNKS, key(path)[:2], key(path) + ".audio")


def write(path, data):
    dst = chunk_file(path)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, dst)


# Fill work/chunks from a delivered dataset instead of the corpora. sources/indicvoices/transcripts.jsonl and
# sources/hiacc/transcripts.jsonl give each file's path in the dataset (the HiACC corpus path is rebuilt from the
# split given there).
# Only the chunks the delivered records use are there. The plan lists every candidate chunk (95,819), of which the
# stitched clips used 38,374 and the delivered records 36,867, so the rest stay missing;
# build.py --from-specs then renders exactly the clips whose chunks are present.
def from_dataset(root):
    import shutil
    plan = json.load(open(os.path.join(C.ARCHIVE, C.BATCH, "plan.json"), encoding="utf8"))
    # sources/<corpus>/transcripts.jsonl says where each file is (the folders are split into subfolders for the Hub)
    hiacc, iv = {}, {}
    meta = os.path.join(root, "sources", "hiacc", "transcripts.jsonl")
    if os.path.isfile(meta):
        for line in open(meta, encoding="utf8"):
            r = json.loads(line)
            hiacc[f"Corpus/adult/audio/{r['split']}/{r['file']}"] = os.path.join(root, r["source_file"])
    meta = os.path.join(root, "sources", "indicvoices", "transcripts.jsonl")
    if os.path.isfile(meta):
        for line in open(meta, encoding="utf8"):
            r = json.loads(line)
            iv[r["file"]] = os.path.join(root, r["source_file"])
    present = missing = linked = 0
    for run in plan["runs"]:
        for c in run["chunks"]:
            dst = chunk_file(c["path"])
            if os.path.exists(dst):
                present += 1
                continue
            src = iv.get(c["path"]) if run["corpus"] == "iv" else hiacc.get(c["path"])
            if not src or not os.path.isfile(src):
                missing += 1
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            try:
                os.link(src, dst)
            except OSError:
                shutil.copyfile(src, dst)
            linked += 1
    print(f"planned chunks: {present} already in work/chunks, {linked} taken from {root}, {missing} not in the dataset "
          f"(candidate chunks the delivered records do not use: never stitched, or part of a clip held back later)", flush=True)
    return 0


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--from-dataset":
        return from_dataset(sys.argv[2])
    plan = json.load(open(os.path.join(C.ARCHIVE, C.BATCH, "plan.json"), encoding="utf8"))
    need, hiacc = {}, []
    for run in plan["runs"]:
        for c in run["chunks"]:
            if os.path.exists(chunk_file(c["path"])):
                continue
            if run["corpus"] == "iv":
                need.setdefault((c["shard"], c["rg"]), []).append(c["path"])
            else:
                hiacc.append(c["path"])
    print("row groups to fetch", len(need), "| HiACC files to fetch", len(hiacc), flush=True)
    if need and not C.IV_MOUNT:
        sys.exit("set ENGINE_IV_MOUNT to the folder with the IndicVoices Hindi train-*.parquet shards, "
                 "or use --from-dataset <dataset> to take the chunks from a delivered dataset")
    if hiacc and not C.HIACC_ZIP:
        sys.exit("set ENGINE_HIACC_ZIP to the HiACC corpus zip, or use --from-dataset <dataset>")

    def one(item):
        (shard, rg), paths = item
        f = os.path.join(C.IV_MOUNT, shard)
        col = pq.ParquetFile(f).read_row_group(rg, columns=["audio_filepath"]).column("audio_filepath").combine_chunks()
        names, blobs = col.field("path").to_pylist(), col.field("bytes")
        wanted = set(paths)
        for i, n in enumerate(names):
            if n in wanted:
                write(n, blobs[i].as_py())
                wanted.discard(n)
        if wanted:
            raise RuntimeError(f"{shard} rg {rg}: {len(wanted)} chunks not found")
        return shard, rg, 0

    def safe(item):
        try:
            return one(item)
        except Exception as e:  # one failed block must not lose the others; a rerun fetches only what is missing
            return item[0][0], item[0][1], repr(e)[:200]

    failed = []
    start = time.time()
    with ThreadPoolExecutor(6) as ex:
        for i, (shard, rg, n) in enumerate(ex.map(safe, need.items()), 1):
            if isinstance(n, str):
                failed.append((shard, rg, n))
                print(f"{i}/{len(need)} FAILED {shard[:11]} rg{rg}: {n}", flush=True)
                continue
            left = (time.time() - start) / i * (len(need) - i) / 60
            print(f"{i}/{len(need)} {shard[:11]} rg{rg} done, about {left:.0f} min left", flush=True)
    if hiacc:
        z = zipfile.ZipFile(C.HIACC_ZIP)
        for i, p in enumerate(hiacc, 1):
            write(p, z.read(p))
            if i % 500 == 0:
                print("HiACC", i, "/", len(hiacc), flush=True)
    if failed:
        print("FETCH INCOMPLETE:", len(failed), "row groups failed. Run this step again.", flush=True)
        return 1
    print("fetch complete", flush=True)


if __name__ == "__main__":
    sys.exit(main())
