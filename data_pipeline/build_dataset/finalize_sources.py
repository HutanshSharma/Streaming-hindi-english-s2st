# Put the source audio of one corpus inside the dataset folder and point source.source_file at it.
#
# The organisers asked for the original source clips to be in the repository whenever the corpus is not openly
# downloadable, and for the raw team recordings to be shipped as they are. This brings the files in one corpus at a
# time, into <dataset>/<to>/, and rewrites source_file in <dataset>/manifest.jsonl where it has to; nothing else
# in any record changes. The layout is sources/<corpus>/audio/<file>, with the text of those files in
# sources/<corpus>/transcripts.jsonl (write_source_text.py).
#
#     # team recordings: the records already name sources/recordings/audio/<record id>.<ext>; bring the files in
#     python finalize_sources.py --dataset merged --corpus "team recordings" --from <raw recordings> --to sources/recordings/audio
#
#     # HiACC: the referenced corpus files, by bare file name (the names are unique in the corpus)
#     python finalize_sources.py --dataset merged --corpus HiACC --from <hiacc files> --to sources/hiacc/audio --flatten --search
#
#     # IndicVoices: the chunk files the stitching used, by bare file name
#     python finalize_sources.py --dataset merged --corpus IndicVoices --from <chunks folder> --to sources/indicvoices/audio --flatten --search
#
# --corpus matches the start of source.corpus. A source_file that already lies under --to is kept as it is, and its
# file is copied from --from (by bare name) if the dataset does not have it yet. Any other source_file is looked up
# as <from>/<source_file>, or by bare name anywhere under --from with --search, copied, and rewritten to its place
# under --to (--flatten: the bare file name). Destination names must be unique, or the run stops before writing
# anything. The script can be rerun.

import argparse
import io
import json
import os
import shutil


def segments(rec):
    return rec["source"] if isinstance(rec["source"], list) else [rec["source"]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True, help="the merged dataset folder (holds manifest.jsonl)")
    ap.add_argument("--corpus", required=True, help="start of source.corpus of the records to treat")
    ap.add_argument("--from", dest="src_root", required=True, help="folder holding the source files")
    ap.add_argument("--to", required=True, help="folder inside the dataset to copy into, e.g. sources/hiacc/audio")
    ap.add_argument("--flatten", action="store_true", help="keep only the bare file name")
    ap.add_argument("--search", action="store_true", help="find a file by bare name anywhere under --from")
    ap.add_argument("--mode", choices=["copy", "link"], default="copy")
    args = ap.parse_args()
    to = args.to.strip("/")

    man_path = os.path.join(args.dataset, "manifest.jsonl")
    lines = [l for l in io.open(man_path, encoding="utf-8") if l.strip()]
    index = {}
    for folder, _, files in os.walk(args.src_root):
        for f in files:
            index.setdefault(f, os.path.join(folder, f))

    # plan every copy first, so a missing file or a name collision stops the run before anything is written
    plan, dests = [], {}
    for line in lines:
        rec = json.loads(line)
        for seg in segments(rec):
            if not seg["corpus"].startswith(args.corpus):
                continue
            old = seg["source_file"]
            in_place = old.startswith(to + "/")
            if in_place or args.search:
                src = index.get(os.path.basename(old))
            else:
                src = os.path.join(args.src_root, old)
            if not src or not os.path.isfile(src):
                raise SystemExit(f"{rec['id']}: source file not found: {old} (under {args.src_root})")
            if in_place:
                new = old
            elif args.flatten:
                new = f"{to}/{os.path.basename(old)}"
            else:
                new = f"{to}/{old.replace(os.sep, '/')}"
            if dests.get(new, src) != src:
                raise SystemExit(f"two different files would both become {new}: {dests[new]} and {src}")
            dests[new] = src
            if not in_place:
                plan.append((rec, old, new))
    print(f"{len(dests)} files of '{args.corpus}' to have under {to}; {len(plan)} source references to rewrite")

    for new, src in dests.items():
        dst = os.path.join(args.dataset, new)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src):
            continue
        if args.mode == "link":
            os.link(src, dst)
        else:
            shutil.copy2(src, dst)

    # rewrite the manifest: only the planned source_file values change, every other line is copied as it is
    renames = {(rec["id"], old): new for rec, old, new in plan}
    changed_ids = {rec["id"] for rec, _, _ in plan}
    out, touched = [], 0
    for line in lines:
        rec = json.loads(line)
        if rec["id"] not in changed_ids:
            out.append(line if line.endswith("\n") else line + "\n")
            continue
        for seg in segments(rec):
            seg["source_file"] = renames.get((rec["id"], seg["source_file"]), seg["source_file"])
        out.append(json.dumps(rec, ensure_ascii=False) + "\n")
        touched += 1
    if touched:
        tmp = man_path + ".tmp"
        io.open(tmp, "w", encoding="utf-8", newline="\n").writelines(out)
        os.replace(tmp, man_path)
    print(f"files in {to}: {len(dests)}; records rewritten: {touched}")


if __name__ == "__main__":
    main()
