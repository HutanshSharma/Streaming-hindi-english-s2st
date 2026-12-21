# Output files of a run.
#
#     <out>/manifest.jsonl   records that passed every check (the dataset)
#     <out>/excluded.jsonl   records held back, with their QA, for someone to review
#     <out>/qa.jsonl         QA for every processed clip
#     <out>/review.csv       where to listen first in each clip: held-back clips, every spoken
#                            number, and where the checker ASR heard something else (generator/review.py)
#     <out>/run_stats.json   settings, counts, flag totals, model and library versions
#
# Lines are written and flushed as each clip finishes, so an interrupted run keeps
# everything done so far; the files are sorted by id when the run closes. With resume=True
# (--resume) a run continues in the same folder: the clips its files already hold are counted
# and skipped, and the totals and review.csv cover the whole run.
import csv
import json
import os

REVIEW_COLUMNS = ["clip", "status", "start", "end", "kind", "transcript", "heard"]


# What the transcript header says about the English, for the review line of a held-back clip.
def _header_note(qa):
    header = qa.get("header", {})
    notes = [f"{key}: {header[key]}" for key in ("translation_issues", "translation_unclear") if header.get(key)]
    return f" [{'; '.join(notes)}]" if notes else ""


class RunOutputs:
    def __init__(self, out_dir, resume=False):
        self.out_dir = out_dir
        os.makedirs(out_dir, exist_ok=True)
        self.paths = {name: os.path.join(out_dir, f"{name}.jsonl") for name in ("manifest", "qa", "excluded")}
        self.kept, self.excluded, self.flag_counts, self.hours = 0, 0, {}, 0.0
        self.review, self.done = [], set()
        if resume:
            self._take_up()
        self.files = {name: open(path, "a" if resume else "w", encoding="utf-8") for name, path in self.paths.items()}

    # Count what an interrupted run already wrote, so its clips are skipped and the totals
    # cover the whole run. A clip is done when both its QA row and its record are there. A
    # line cut off in the middle, or a QA row whose record was never written (the run stopped
    # between the two), is removed from the files and that clip is processed again.
    def _take_up(self):
        stored = {_row_id(row) for name in ("manifest", "excluded") for row in _rows(self.paths[name])}
        for qa in _rows(self.paths["qa"]):
            if qa["id"] in stored and qa["id"] not in self.done:
                self.done.add(qa["id"])
                self._count(qa)
        for path in self.paths.values():
            if os.path.exists(path):
                seen = set()
                _rewrite(path, (row for row in _rows(path)
                                if _row_id(row) in self.done and _row_id(row) not in seen and not seen.add(_row_id(row))))

    def add(self, record, qa):
        self._write("qa", qa)
        self._write("excluded" if qa["excluded_for"] else "manifest",
                    {"record": record, "qa": qa} if qa["excluded_for"] else record)
        self.done.add(qa["id"])
        self._count(qa)

    # Totals and review rows of one clip.
    def _count(self, qa):
        for flag in qa["flags"]:
            self.flag_counts[flag] = self.flag_counts.get(flag, 0) + 1
        status = "held back" if qa["excluded_for"] else "kept"
        if qa["excluded_for"]:
            check = qa["transcript_check"]
            self.review.append({"clip": qa["id"], "status": status, "start": 0.0, "end": qa["duration"],
                                "kind": "held_back",
                                "transcript": ", ".join(qa["excluded_for"]) + _header_note(qa),
                                "heard": (f"similarity {check['hindi_sim']:.3f} (threshold {check.get('min_hindi_sim', '-')})"
                                          if check.get("hindi_sim") is not None else f"heard: {qa.get('asr_text', '')[:80]}")})
        self.review += [{"clip": qa["id"], "status": status, **item} for item in qa.get("review", [])]
        if qa["excluded_for"]:
            self.excluded += 1
        else:
            self.kept += 1
            self.hours += qa["duration"] / 3600

    def _write(self, name, row):
        self.files[name].write(json.dumps(row, ensure_ascii=False) + "\n")
        self.files[name].flush()

    def close(self):
        for f in self.files.values():
            f.close()
        for path in self.paths.values():
            _rewrite(path, sorted(_rows(path), key=_row_id))
        # utf-8-sig so spreadsheet programs show the Devanagari correctly
        with open(os.path.join(self.out_dir, "review.csv"), "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=REVIEW_COLUMNS)
            writer.writeheader()
            writer.writerows(sorted(self.review, key=lambda r: (r["clip"], r["kind"] != "held_back", r["start"])))

    def write_stats(self, stats):
        with open(os.path.join(self.out_dir, "run_stats.json"), "w", encoding="utf-8") as f:
            json.dump(stats, f, ensure_ascii=False, indent=1)


def _row_id(row):
    return row.get("id") or row["record"]["id"]


# Rows of a .jsonl file. A line that does not parse (cut off when a run was stopped) is skipped.
def _rows(path):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except ValueError:
                continue


# Replace a .jsonl file in one step, so that a stop in the middle cannot leave half a file.
def _rewrite(path, rows):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    os.replace(path + ".tmp", path)
