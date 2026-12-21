"""Step 1 of 5. Chooses source chunks from metadata only, with no audio, and writes archive/<batch>/plan.json.

A run is a maximal stretch of consecutive chunks from one recording side and one speaker in which every chunk passed
the metadata gates. Runs are later cut into clips by build.py, after the audio gates have had their say.
"""
import ast
import glob
import json
import os
import random
import re
import unicodedata
from collections import defaultdict

import pandas as pd
import pyarrow.parquet as pq

import config as C
import hiacc_text as H

LATIN_OR_DIGIT = re.compile(r"[A-Za-z0-9०-९]")
SCORES = [(n, re.compile(p), w) for n, (p, w) in C.SCORE_PATTERNS.items()]


def score(text):
    return sum(w * len(p.findall(text)) for _, p, w in SCORES)


def category(scenario, task):
    if scenario == "Conversation":
        return "phone"
    if task in C.SCRIPTS:
        return "scripts"
    if task in C.ROLEPLAY:
        return "roleplay"
    if task == "Product Review":
        return "review"
    if task in C.DOMAIN:
        return "domain"
    return "general" if scenario == "Extempore" else "other"


def load_iv():
    rg_sizes = json.load(open(os.path.join(C.ARCHIVE, "iv_row_groups.json")))
    frames = []
    cols = ["audio_filepath", "duration", "verbatim", "speaker_id", "scenario", "task_name", "verification_report", "gender", "state", "age_group", "area", "district"]
    for f in sorted(glob.glob(C.IV_META + "/train-*.parquet")):  # the valid split stays out of the dataset
        name = os.path.basename(f)
        x = pq.read_table(f, columns=cols).to_pandas()
        sizes = rg_sizes[name]
        assert len(x) == sum(sizes), name
        x["shard"] = name
        x["rg"] = [i for i, n in enumerate(sizes) for _ in range(n)]
        frames.append(x)
    df = pd.concat(frames, ignore_index=True)
    df["path"] = df.audio_filepath.map(lambda a: a["path"])
    m = df.path.str.extract(r"^(?P<sess>.+?)(?:_(?P<ch>\d+))?_chunk_(?P<idx>\d+)\.\w+$")
    df = pd.concat([df, m], axis=1)
    df["idx"] = df.idx.astype(int)
    df["ch"] = df.ch.fillna("x")
    df["text"] = df.verbatim.fillna("").map(lambda t: unicodedata.normalize("NFC", re.sub(r"\s+", " ", t).strip()))
    df["n_words"] = df.text.str.split().map(len)
    df["cat"] = [category(a, b) for a, b in zip(df.scenario, df.task_name)]
    flags = df.verification_report.map(ast.literal_eval)
    wps = df.n_words / df.duration.clip(lower=0.01)
    df["reject"] = ""
    rules = [
        ("flagged_by_corpus", flags.map(lambda r: any(r.get(k) is True for k in C.BAD_FLAGS))),
        ("unintelligible_tag", df.text.str.contains("<unintelligible>", regex=False)),
        ("too_short", df.duration < C.MIN_CHUNK_S),
        ("empty_text", df.n_words == 0),
        ("latin_or_digit", df.text.map(lambda t: bool(LATIN_OR_DIGIT.search(t)))),
        ("bracket_tag", df.text.str.contains(r"[<>\[\]{}]")),
        ("words_per_second", (wps < C.WPS_RANGE[0]) | (wps > C.WPS_RANGE[1])),
    ]
    for name, mask in rules:
        df.loc[mask & (df.reject == ""), "reject"] = name
    return df, {name: int((df.reject == name).sum()) for name, _ in rules}


def iv_runs(df):
    runs = []
    for (sess, ch), g in df.sort_values("idx").groupby(["sess", "ch"], sort=True):
        if g.speaker_id.nunique() != 1:
            continue
        cur, prev = [], None
        for r in g.itertuples():
            if r.reject or (prev is not None and r.idx != prev + 1):
                if cur:
                    runs.append(cur)
                cur = []
            if not r.reject:
                cur.append(r)
            prev = r.idx
        if cur:
            runs.append(cur)
    out = []
    for run in runs:
        dur = sum(r.duration for r in run)
        cat = run[0].cat
        if cat == "other" or dur < C.MIN_CLIP_S[cat]:
            continue
        text = " ".join(r.text for r in run)
        out.append(dict(
            corpus="iv", cat=cat, speaker=run[0].speaker_id, recording=run[0].sess, channel=run[0].ch, task=run[0].task_name,
            scenario=run[0].scenario, gender=run[0].gender, state=run[0].state, age_group=run[0].age_group, area=run[0].area, district=run[0].district, dur=float(dur), score=score(text) / max(dur, C.RANK_MIN_S),
            rgs=sorted({(r.shard, int(r.rg)) for r in run}),
            chunks=[dict(path=r.path, idx=int(r.idx), dur=float(r.duration), text=r.text, n_words=int(r.n_words),
                         shard=r.shard, rg=int(r.rg)) for r in run]))
    return out


def frozen_on_disk(runs):
    """Which chunks were already downloaded when the plan was first made. Saved once, so rerunning plan.py gives the same plan."""
    path = os.path.join(C.ARCHIVE, C.BATCH, "already_downloaded.json")
    if os.path.exists(path):
        return set(json.load(open(path, encoding="utf8")))
    from fetch import chunk_file

    have = sorted({c["path"] for r in runs for c in r["chunks"] if os.path.exists(chunk_file(c["path"]))})
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(have, open(path, "w", encoding="utf8"), ensure_ascii=False, indent=0)
    return set(have)


def choose_iv(runs, required=()):
    """Scarce categories keep every run. Abundant ones are ranked so entity-rich speech comes first, with a cap per speaker.
    The build was planned while the corpus was still downloading, so abundant runs had to be on disk already or sit in blocks the scarce categories need anyway."""
    rng = random.Random(C.SEED)
    chosen = []
    on_disk = blocks = None
    if not C.TEST:
        on_disk = frozen_on_disk(runs + list(required))
        scarce = [r for r in runs if r["cat"] in ("scripts", "roleplay", "review", "domain")] + list(required)
        blocks = {(c["shard"], c["rg"]) for r in scarce for c in r["chunks"] if c["path"] not in on_disk}
        print(f"  blocks needed for scarce categories {len(blocks)}")
    for cat in ["scripts", "roleplay", "review", "domain"]:
        pool = sorted((r for r in runs if r["cat"] == cat), key=lambda r: r["chunks"][0]["path"])
        rng.shuffle(pool)
        pool.sort(key=lambda r: -r["score"])
        chosen += pool
        print(f"  {cat:9s} keeps all {len(pool)} runs, {sum(r['dur'] for r in pool) / 3600:.1f} h, {len({r['speaker'] for r in pool})} speakers")
    for cat, hours in C.FETCH_H.items():
        pool = sorted((r for r in runs if r["cat"] == cat), key=lambda r: r["chunks"][0]["path"])
        rng.shuffle(pool)
        pool.sort(key=lambda r: -r["score"])  # stable, so the seeded shuffle only breaks ties
        got, seen, picked = 0.0, defaultdict(float), []
        for r in pool:
            if got >= hours * 3600:
                break
            if seen[r["speaker"]] >= C.SPEAKER_CAP_S[cat]:
                continue
            if blocks is not None and not all(c["path"] in on_disk or (c["shard"], c["rg"]) in blocks for c in r["chunks"]):
                continue
            seen[r["speaker"]] += r["dur"]
            got += r["dur"]
            picked.append(r)
        chosen += picked
        print(f"  {cat:9s} pool {sum(r['dur'] for r in pool) / 3600:.1f} h | chose {got / 3600:.1f} h, {len(seen)} speakers")
    print(f"  row groups needed {len({tuple(x) for r in chosen for x in r['rgs']})}")
    return chosen


def unintelligible_runs(df):
    """Chunks whose whole transcript is the unintelligible tag. Sarvam asked teams to include these on purpose, with empty output."""
    tag_only = df.text.str.replace("<unintelligible>", " ", regex=False).str.strip() == ""
    x = df[tag_only & df.text.str.contains("<unintelligible>", regex=False) & (df.duration >= C.MIN_UNINTELLIGIBLE_S)]
    return [dict(corpus="iv", cat="unintelligible", speaker=r.speaker_id, recording=r.sess, channel=r.ch, task=r.task_name, scenario=r.scenario, gender=r.gender, state=r.state, age_group=r.age_group, area=r.area, district=r.district,
                 dur=float(r.duration), score=0.0, rgs=[(r.shard, int(r.rg))],
                 chunks=[dict(path=r.path, idx=int(r.idx), dur=float(r.duration), text=r.text, n_words=int(r.n_words), shard=r.shard, rg=int(r.rg))]) for r in x.itertuples()]


def hiacc_runs():
    data = H.load(C.HIACC_META)
    tr = H.Transliterator(C.LEXICON)
    info = {r["PID"]: r for r in pd.read_csv(os.path.join(C.HIACC_META, "Corpus__adult__metadata__speaker_info.csv")).to_dict("records")}
    runs, stats = [], defaultdict(int)
    by_spk = defaultdict(list)
    for name, d in data.items():
        by_spk[name[:4]].append((int(name[4:7]), name, d))
    for spk in sorted(by_spk):
        cur, prev = [], None
        for idx, name, d in sorted(by_spk[spk], key=lambda x: x[0]):
            held_out = d["split"] == "test"  # kept as an unseen code-mix evaluation set
            prompt = H.is_prompt(d["text"])
            stats["held_out_test" if held_out else "prompt" if prompt else "kept"] += 1
            if held_out or prompt or (prev is not None and idx != prev + 1):
                if cur:
                    runs.append((spk, cur))
                cur = []
            if not (held_out or prompt):
                text = tr.text(d["text"])
                latin, hindi = H.counts(d["text"])
                split = {"train": "train_split", "val": "val_split"}[d["split"]]
                cur.append(dict(path=f"Corpus/adult/audio/{split}/{name}", idx=idx, dur=d["dur"], text=text, text_source=d["text"],
                                n_words=len(text.split()), en_words=latin, hi_words=hindi))
            prev = idx
        if cur:
            runs.append((spk, cur))
    out = []
    for spk, chunks in runs:
        dur = sum(c["dur"] for c in chunks)
        if dur < C.MIN_CLIP_S["hiacc"]:
            stats["run_too_short"] += 1
            continue
        out.append(dict(corpus="hiacc", cat="hiacc", speaker="hiacc-" + spk, recording="hiacc-" + spk, channel="x", task="HiACC interview and story",
                        gender={"F": "Female", "M": "Male"}.get(info.get(spk, {}).get("Gender")), state=None, age=info.get(spk, {}).get("Age"), dur=float(dur),
                        score=0.0, rgs=[], chunks=chunks))
    return out, dict(stats)


def main():
    df, rejects = load_iv()
    print("IndicVoices train chunks", len(df), "hours", round(df.duration.sum() / 3600, 1))
    print("metadata rejects", rejects)
    runs = iv_runs(df)
    print("runs", len(runs), "hours", round(sum(r["dur"] for r in runs) / 3600, 1))
    un = unintelligible_runs(df)
    chosen = choose_iv(runs, un)
    print("unintelligible clips", len(un), "hours", round(sum(r["dur"] for r in un) / 3600, 2))
    hi, stats = hiacc_runs()
    print("HiACC files", stats, "runs", len(hi), "hours", round(sum(r["dur"] for r in hi) / 3600, 2))
    all_runs = chosen + un + hi
    if C.TEST:  # only audio that is already on disk, spread across categories
        from fetch import chunk_file

        rng = random.Random(C.SEED)
        rng.shuffle(all_runs)
        kept, used = [], defaultdict(int)
        for r in all_runs:
            if used[r["cat"]] < int(os.environ.get("ENGINE_TEST_RUNS", "60")) and all(os.path.exists(chunk_file(c["path"])) for c in r["chunks"]):
                kept.append(r)
                used[r["cat"]] += 1
        all_runs = sorted(kept, key=lambda r: -r["score"])
        print("test mode runs", dict(used))
    plan = dict(seed=C.SEED, batch=C.BATCH, metadata_rejects=rejects, hiacc=stats, runs=all_runs)
    outdir = os.path.join(C.ARCHIVE, C.BATCH)
    os.makedirs(outdir, exist_ok=True)
    json.dump(plan, open(os.path.join(outdir, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=0)
    print("chunks planned", sum(len(r["chunks"]) for r in plan["runs"]), "hours", round(sum(r["dur"] for r in plan["runs"]) / 3600, 2))


if __name__ == "__main__":
    main()
