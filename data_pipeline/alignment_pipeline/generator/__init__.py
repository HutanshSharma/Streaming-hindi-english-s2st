# Stage 3: turn aligned clips into the dataset and the review material.
#
# - record.py    the manifest record (one JSON line per clip)
# - qa.py        quality flags, including the clip-level transcript check
# - validate.py  every dataset rule, checked per record (also a command)
# - textgrid.py  Praat TextGrids for listening and hand-correcting word times
# - writers.py   manifest.jsonl / qa.jsonl / excluded.jsonl / run_stats.json
