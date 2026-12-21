# Split folders with too many files into numbered subfolders, and rewrite the paths that point into them.
#
#     python shard_layout.py --dataset <dataset> [--max-per-folder 10000] [--per 1000]
#
# Hugging Face refuses a commit that leaves more than 10,000 files in one directory. The dataset has 19,916 WAVs in
# audio/ and 35,873 chunks in sources/indicvoices/audio/, so those two folders are split: the files directly in the
# folder are sorted by name and moved, 1,000 at a time, into subfolders 000, 001, 002, ...
#
#     audio/rec-000001.wav ... audio/rec-001000.wav   -> audio/000/      audio/rec-001001.wav ... -> audio/001/ ...
#     sources/indicvoices/audio/<chunk>               -> sources/indicvoices/audio/<NNN>/<chunk>
#
# Folders with at most --max-per-folder files (sources/recordings/audio, sources/hiacc/audio) stay flat. Every
# `audio` and `source.source_file` in manifest.jsonl and every `source_file` in sources/*/transcripts.jsonl is
# rewritten to the new path; nothing else changes. The rule depends only on the set of file names, so a rebuild that
# produces the same files produces the same layout. Running it again on a split dataset changes nothing.
import argparse
import io
import json
import os
import sys


def split_folder(root, rel, per):
    folder = os.path.join(root, *rel.split("/"))
    names = sorted(n for n in os.listdir(folder) if os.path.isfile(os.path.join(folder, n)))
    moves = {}
    for i, name in enumerate(names):
        sub = f"{i // per:03d}"
        os.makedirs(os.path.join(folder, sub), exist_ok=True)
        os.replace(os.path.join(folder, name), os.path.join(folder, sub, name))
        moves[f"{rel}/{name}"] = f"{rel}/{sub}/{name}"
    return moves


def rewrite_jsonl(path, fields, moves):
    changed = 0
    out = []
    for line in io.open(path, encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        for key in fields:
            if key == "source":
                for s in (r["source"] if isinstance(r["source"], list) else [r["source"]]):
                    if s["source_file"] in moves:
                        s["source_file"] = moves[s["source_file"]]
                        changed += 1
            elif r.get(key) in moves:
                r[key] = moves[r[key]]
                changed += 1
        out.append(json.dumps(r, ensure_ascii=False) + "\n")
    io.open(path, "w", encoding="utf-8", newline="\n").write("".join(out))
    return changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--max-per-folder", type=int, default=10000, help="folders with more files than this are split")
    ap.add_argument("--per", type=int, default=1000, help="files per subfolder")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    root = args.dataset

    folders = ["audio"] + [f"sources/{c}/audio" for c in sorted(os.listdir(os.path.join(root, "sources")))
                           if os.path.isdir(os.path.join(root, "sources", c, "audio"))]
    moves = {}
    for rel in folders:
        folder = os.path.join(root, *rel.split("/"))
        flat = sum(os.path.isfile(os.path.join(folder, n)) for n in os.listdir(folder))
        if flat > args.max_per_folder:
            m = split_folder(root, rel, args.per)
            moves.update(m)
            print(f"{rel}: {len(m)} files moved into {len(set(v.split('/')[-2] for v in m.values()))} subfolders")
        else:
            print(f"{rel}: {flat} files, left flat")
    if not moves:
        print("nothing to do")
        return
    n = rewrite_jsonl(os.path.join(root, "manifest.jsonl"), ("audio", "source"), moves)
    print(f"manifest.jsonl: {n} paths rewritten")
    for c in sorted(os.listdir(os.path.join(root, "sources"))):
        t = os.path.join(root, "sources", c, "transcripts.jsonl")
        if os.path.isfile(t):
            print(f"sources/{c}/transcripts.jsonl: {rewrite_jsonl(t, ('source_file',), moves)} paths rewritten")


if __name__ == "__main__":
    main()
