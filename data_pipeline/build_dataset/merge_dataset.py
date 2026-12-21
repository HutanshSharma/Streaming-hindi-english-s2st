# Merge Part A manifests into one dataset folder under sequential record ids.
#
#     python merge_dataset.py --out merged \
#         --source indic <manifest.jsonl> <folder its audio paths are relative to> \
#         --source team <manifest.jsonl> <folder its audio paths are relative to>
#
# The sources are taken in the order given and their records in manifest order. Every clip is copied (or hard
# linked) into <out>/audio/ under the next id (rec-000001, rec-000002, ...), the record's "id" and "audio" are
# rewritten to match and everything else in the record is left exactly as it was. <out>/manifest.jsonl collects the
# rewritten records. Nothing else is written.
#
# The stitched clips come with the stitching's clip ids and get rec-000001 onward. The team records already carry
# the ids they have in the dataset (rec-017319 onward) and, coming second, are given the same ids again. A record
# that already has an id of this form but would be given a different one stops the run, so a wrong order or a
# missing record cannot renumber the dataset silently.

import argparse
import io
import json
import os
import re
import shutil


def locate(root, rec):
    # the manifest's own path first; then the <category>/<id>.wav layout the
    # stitched set was written in, which the manifest path does not mention
    cands = [rec["audio"]]
    cat = rec["id"].split("-")[0]
    cands.append(f"audio/{cat}/{rec['id']}.wav")
    for rel in cands:
        full = os.path.join(root, rel)
        if os.path.isfile(full):
            return full
    raise SystemExit(f"{rec['id']}: audio not found under {root} (tried {cands})")


def place(src, dst, mode):
    if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src):
        return
    if mode == "link":
        os.link(src, dst)
    else:
        shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True, help="folder to build the merged dataset in")
    ap.add_argument("--source", nargs=3, action="append", required=True,
                    metavar=("NAME", "MANIFEST", "AUDIO_ROOT"),
                    help="a short name for the source, its manifest, and the folder "
                         "its audio paths are relative to; repeatable, merged in this order")
    ap.add_argument("--mode", choices=["copy", "link"], default="copy",
                    help="copy leaves the originals in place (default); link makes "
                         "hard links, which costs no disk but needs the same drive")
    ap.add_argument("--prefix", default="rec", help="id prefix (default rec -> rec-000001)")
    args = ap.parse_args()

    audio_dir = os.path.join(args.out, "audio")
    man_path = os.path.join(args.out, "manifest.jsonl")
    if os.path.exists(man_path):
        raise SystemExit(f"{man_path} already exists; merge into an empty folder")
    os.makedirs(audio_dir, exist_ok=True)
    own_id = re.compile(rf"{re.escape(args.prefix)}-\d{{6}}")

    n = 0
    with io.open(man_path, "w", encoding="utf-8", newline="\n") as man:
        for name, manifest, root in args.source:
            records = [json.loads(l) for l in io.open(manifest, encoding="utf-8") if l.strip()]
            first = n + 1
            for rec in records:
                n += 1
                new_id = f"{args.prefix}-{n:06d}"
                if own_id.fullmatch(rec["id"]) and rec["id"] != new_id:
                    raise SystemExit(f"{name}: record {rec['id']} would become {new_id}; "
                                     f"the sources are in the wrong order or a record is missing")
                new_rel = f"audio/{new_id}.wav"
                place(locate(root, rec), os.path.join(args.out, new_rel), args.mode)
                out = {"id": new_id, "audio": new_rel}
                out.update({k: v for k, v in rec.items() if k not in ("id", "audio")})
                man.write(json.dumps(out, ensure_ascii=False) + "\n")
                if (n - first + 1) % 2000 == 0:
                    print(f"  {name}: {n - first + 1} clips", flush=True)
            print(f"{name}: {len(records)} records, {args.prefix}-{first:06d} to {args.prefix}-{n:06d}", flush=True)
    print(f"merged dataset: {n} records; manifest {man_path}; audio {audio_dir}")


if __name__ == "__main__":
    main()
