#!/usr/bin/env python3
"""Tests for bulbul_tts.py against the local mock server. No real API calls are made.

    python test_bulbul_tts.py            # about 2 minutes
    python test_bulbul_tts.py --keep     # keep the working folder to look at

Uses the first 60 records of the real manifest (plus one made-up record with awkward text) when the
manifest is there, otherwise made-up records only.
"""
import argparse
import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bulbul_tts as cli            # noqa: E402
import mock_bulbul_server as mock   # noqa: E402

SCRIPT = HERE / "bulbul_tts.py"
KEY = "mock-key-DO-NOT-LEAK-12345"
PAIR_KEYS = ["record_id", "sentence", "target_text", "bulbul", "audio", "seconds", "sha256", "request_id", "created"]
results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok)))
    print("  %s  %s%s" % ("PASS" if ok else "FAIL", name, "" if ok or not detail else "   <- " + str(detail)[:300]),
          flush=True)


def run(args, key=KEY, timeout=900):
    env = os.environ.copy()
    env.pop(cli.KEY_ENV, None)                 # whatever variable name the script reads the key from
    if key is not None:
        env[cli.KEY_ENV] = key
    env["PYTHONIOENCODING"] = "utf-8"
    p = subprocess.run([sys.executable, str(SCRIPT)] + [str(a) for a in args], env=env, timeout=timeout,
                       stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode("utf-8", errors="replace")


def read_pairs(out):
    path = Path(out) / "pairs.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def read_lines(path):
    path = Path(path)
    return [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.exists() else []


def flag_rows(out):
    rows = cli.load_flags(Path(out) / "flags.csv")
    return {k: set(r["flags"].split(";")) for k, r in rows.items()}


def build_manifest(work):
    records = []
    if cli.DEFAULT_MANIFEST.is_file():
        with open(cli.DEFAULT_MANIFEST, encoding="utf-8") as f:
            for line in f:
                rec = json.loads(line)
                records.append({"id": rec["id"], "audio": rec["audio"], "duration": rec["duration"],
                                "sentences": rec["sentences"]})
                if len(records) == 60:
                    break
    else:
        rng = random.Random(1)
        for n in range(60):
            records.append({"id": "rec-%06d" % (n + 1), "sentences": [
                {"en_text": " ".join("word%d" % rng.randrange(10 ** 6) for _ in range(rng.randrange(1, 30))) + "."}
                for _ in range(rng.randrange(1, 6))]})
    records.append({"id": "rec-900001", "sentences": [
        {"en_text": "Wait, so then I..."},
        {"en_text": "He said — no, it’s 25,000 rupees, not 2.5 lakh?"},
        {"en_text": "A" + " very long line" * 69 + " ends."},
        {"en_text": "cl- close the, um, um, account"},
        {"en_text": "Ok."},
    ]})
    path = work / "manifest.jsonl"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    tasks = [(r["id"], i, s["en_text"]) for r in records for i, s in enumerate(r["sentences"])]
    return path, records, tasks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, default=None, help="working folder (default: a new temp folder)")
    ap.add_argument("--keep", action="store_true")
    opts = ap.parse_args()
    work = opts.work or Path(tempfile.mkdtemp(prefix="bulbul_tts_test_"))
    if work.exists() and opts.work:
        shutil.rmtree(work)
    work.mkdir(parents=True, exist_ok=True)
    manifest, records, tasks = build_manifest(work)
    texts = {(r, i): t for r, i, t in tasks}
    n = len(tasks)
    print("Test manifest: %d records, %d sentences, longest %d characters\nWorking in %s"
          % (len(records), n, max(len(t) for t in texts.values()), work))
    outputs = []

    # ------------------------------------------------------------------ A
    print("\nA. Clean run, server enforcing the same rate limit the script is told (1200/min)")
    srv = mock.MockServer(port=0, limit=120, window=6.0).start()
    out = work / "A"
    base = ["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200]
    t0 = time.monotonic()
    rc, text = run(base)
    took = time.monotonic() - t0
    outputs.append(text)
    pairs = read_pairs(out)
    check("exit code 0", rc == 0, text[-600:])
    check("one pairs.jsonl line per sentence (%d)" % n, len(pairs) == n and
          {(p["record_id"], p["sentence"]) for p in pairs} == set(texts), len(pairs))
    check("pairs.jsonl lines have exactly the required fields, in order",
          all(list(p.keys()) == PAIR_KEYS for p in pairs))
    check("settings record is exact on every line", all(p["bulbul"] == mock.EXPECTED for p in pairs))
    check("target_text is exactly the manifest en_text",
          all(p["target_text"] == texts[(p["record_id"], p["sentence"])] for p in pairs))
    check("audio path is audio/<NNN>/<record id>_sNN_en.wav",
          all(p["audio"] == "audio/%s/%s_s%02d_en.wav" % (p["record_id"][4:7], p["record_id"], p["sentence"])
              for p in pairs))
    ok_file = ok_sha = ok_fmt = ok_bytes = ok_secs = True
    for p in pairs:
        path = out / p["audio"]
        if not path.is_file():
            ok_file = False
            continue
        data = path.read_bytes()
        ok_sha &= hashlib.sha256(data).hexdigest() == p["sha256"]
        ok_bytes &= data == mock.make_wav(mock.SECONDS_PER_CHAR * len(p["target_text"]))
        with wave.open(str(path)) as w:
            ok_fmt &= (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (24000, 1, 2)
            ok_secs &= abs(w.getnframes() / 24000 - p["seconds"]) < 0.001
    check("every WAV exists", ok_file)
    check("sha256 in pairs.jsonl matches the file", ok_sha)
    check("saved bytes are exactly what the server sent (no editing)", ok_bytes)
    check("WAVs are 24000 Hz, mono, 16-bit", ok_fmt)
    check("seconds matches the WAV length", ok_secs)
    bodies = [e["body"] for e in srv.log]
    check("one request per sentence, none repeated", len(srv.log) == n, len(srv.log))
    check("every request body has exactly text + the six fixed settings",
          all(b is not None and set(b) == {"text"} | set(mock.EXPECTED) for b in bodies))
    check("texts arrived exactly as written ('...', dashes, hyphens, 1,041+ characters)",
          sorted(b["text"] for b in bodies) == sorted(texts.values()))
    check("no forbidden field sent (pitch, loudness, enable_preprocessing, dict_id)",
          not any(set(b) & {"pitch", "loudness", "enable_preprocessing", "dict_id"} for b in bodies))
    check("every request carried the api-subscription-key header", all(e["has_key"] for e in srv.log))
    check("pacing stayed under the server's limit: no 429", all(e["status"] == 200 for e in srv.log))
    rate = n / took * 60
    check("speed is close to the limit (%.0f/min of 1200)" % rate, 800 <= rate <= 1200, rate)
    check("failures.jsonl is empty", read_lines(out / "failures.jsonl") == [])
    check("flags.csv has no rows", flag_rows(out) == {})
    check("no temp files left", not list(out.rglob("*.tmp")))
    check("progress lines printed", text.count(" done (") >= n // 100, text[-400:])
    check("summary.txt written", (out / "summary.txt").is_file() and "sentences in scope" in text)

    # ------------------------------------------------------------------ B
    print("\nB. Run again: nothing to do")
    before = len(srv.log)
    rc, text = run(base)
    outputs.append(text)
    check("exit code 0 and 'Nothing left to do'", rc == 0 and "Nothing left to do" in text, text[-300:])
    check("no request sent", len(srv.log) == before)

    # ------------------------------------------------------------------ C
    print("\nC. Missing WAV, altered WAV, cut-off line in pairs.jsonl")
    victim_a, victim_b, victim_c = pairs[3], pairs[40], pairs[-1]
    (out / victim_a["audio"]).unlink()
    with open(out / victim_b["audio"], "ab") as f:
        f.write(b"\0\0")
    rc, text = run(base)
    outputs.append(text)
    check("refuses to pay twice without --allow-redo (exit 3, no request)",
          rc == 3 and len(srv.log) == before and "--allow-redo" in text, text[-300:])
    lines = (out / "pairs.jsonl").read_text(encoding="utf-8").splitlines()
    (out / "pairs.jsonl").write_bytes(("\n".join(lines[:-1]) + "\n" + lines[-1][:37]).encode("utf-8"))
    rc, text = run(base + ["--allow-redo"])
    outputs.append(text)
    pairs2 = read_pairs(out)
    check("with --allow-redo: exactly the 3 sentences are synthesized again",
          rc == 0 and len(srv.log) == before + 3 and
          sorted(e["body"]["text"] for e in srv.log[before:]) ==
          sorted(p["target_text"] for p in (victim_a, victim_b, victim_c)), (rc, len(srv.log) - before))
    check("pairs.jsonl is clean again: one line per sentence",
          len(pairs2) == n and len({(p["record_id"], p["sentence"]) for p in pairs2}) == n, len(pairs2))
    check("replaced lines kept in pairs_superseded.jsonl", len(read_lines(out / "pairs_superseded.jsonl")) == 2)
    check("all WAVs match their sha256 again",
          all(cli.sha256_file(out / p["audio"]) == p["sha256"] for p in pairs2))
    rc, text = run(base + ["--listen", 10])
    check("--listen 10 copies 10 clips and their texts",
          rc == 0 and len(list((out / "listen").glob("*.wav"))) == 10 and (out / "listen" / "listen.txt").is_file())
    srv.shutdown()

    # ------------------------------------------------------------------ D
    print("\nD. --limit-records: fixed random order (seed 0), and growing the scope resumes")
    srv = mock.MockServer(port=0).start()
    out = work / "D"
    base = ["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200]
    order = [r["id"] for r in records]
    random.Random(0).shuffle(order)
    rc, text = run(base + ["--dry-run", "--limit-records", 5], key=None)
    check("--dry-run needs no key and sends nothing", rc == 0 and len(srv.log) == 0 and "Dry run" in text, text[-300:])
    rc, text = run(base + ["--limit-records", 5])
    outputs.append(text)
    got = {p["record_id"] for p in read_pairs(out)}
    check("pilot of 5 records = first 5 of the seed-0 order", rc == 0 and got == set(order[:5]), got)
    first = len(srv.log)
    rc, text = run(base + ["--limit-records", 5])
    check("same pilot again: no request", rc == 0 and len(srv.log) == first)
    rc, text = run(base + ["--limit-records", 10])
    got = {p["record_id"] for p in read_pairs(out)}
    extra = sum(len(r["sentences"]) for r in records if r["id"] in order[5:10])
    check("pilot of 10 only adds records 6 to 10", rc == 0 and got == set(order[:10]) and
          len(srv.log) == first + extra, (len(srv.log) - first, extra))
    rc, text = run(base)
    check("full run only does the remaining sentences", rc == 0 and len(srv.log) == n and len(read_pairs(out)) == n,
          len(srv.log))
    srv.shutdown()

    # ------------------------------------------------------------------ E
    print("\nE. Killed in the middle, then resumed")
    srv = mock.MockServer(port=0).start()
    out = work / "E"
    base = ["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 600]
    env = dict(os.environ, **{cli.KEY_ENV: KEY})
    proc = subprocess.Popen([sys.executable, str(SCRIPT)] + [str(a) for a in base], env=env,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline and len(read_lines(out / "pairs.jsonl")) < 30:
        time.sleep(0.05)
    proc.kill()
    proc.wait()
    part = len(read_lines(out / "pairs.jsonl"))
    check("killed part-way (%d of %d done)" % (part, n), 30 <= part < n, part)
    whole = True
    for path in (out / "audio").rglob("*.wav"):
        try:
            with wave.open(str(path)) as w:
                whole &= w.getnframes() > 0
        except Exception:
            whole = False
    check("no half-written WAV after the kill", whole)
    rc, text = run(base)
    outputs.append(text)
    pairs = read_pairs(out)
    check("resume finishes everything, one line per sentence",
          rc == 0 and len(pairs) == n and len({(p["record_id"], p["sentence"]) for p in pairs}) == n, (rc, len(pairs)))
    ok200 = sum(1 for e in srv.log if e["status"] == 200)
    check("finished sentences were not requested again (%d requests for %d sentences)" % (ok200, n),
          n <= ok200 <= n + 8, ok200)
    check("no temp files left", not list(out.rglob("*.tmp")))
    srv.shutdown()

    # ------------------------------------------------------------------ F
    print("\nF. Errors and odd clips (500, 503, timeout, dropped connection, 400, wrong format, silence)")
    srv = mock.MockServer(port=0, faults=True, hang_seconds=3.0).start()
    out = work / "F"
    base = ["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200]
    rc, text = run(base + ["--timeout", 1.5, "--backoff-base", 0.1, "--max-consecutive-failures", 100000])
    outputs.append(text)
    kinds = {k: mock.fault_kind(t) for k, t in texts.items()}
    count = {k: sum(1 for v in kinds.values() if v == k) for k in range(mock.FAULT_KINDS)}
    print("     sentences per fault kind: %s" % count)
    pairs = {(p["record_id"], p["sentence"]): p for p in read_pairs(out)}
    fails = {(f["record_id"], f["sentence"]): f for f in map(json.loads, read_lines(out / "failures.jsonl"))}
    check("exit code 1 (some failed)", rc == 1, (rc, text[-400:]))
    check("exactly the always-500 and the 400 sentences are in failures.jsonl",
          set(fails) == {k for k, v in kinds.items() if v in (0, 3)}, len(fails))
    check("everything else finished (503 x2, timeout and dropped connection were retried)",
          set(pairs) == {k for k, v in kinds.items() if v not in (0, 3)}, len(pairs))
    check("500s: given up after 5 tries", all("gave up after 5 tries" in f["error"] and "HTTP 500" in f["error"]
                                              for k, f in fails.items() if kinds[k] == 0))
    check("400s: not retried", all("HTTP 400" in f["error"] for k, f in fails.items() if kinds[k] == 3))
    per_text = {}
    for e in srv.log:
        if e["body"]:
            per_text[e["body"]["text"]] = per_text.get(e["body"]["text"], 0) + 1
    dup = {t for t in texts.values() if list(texts.values()).count(t) > 1}
    check("request counts: 5 for a 500, 1 for a 400, 3 for two 503s, 2 after a timeout or a drop",
          all(per_text[t] == {0: 5, 3: 1, 1: 3, 2: 2, 4: 2}.get(kinds[k], 1)
              for k, t in texts.items() if t not in dup),
          {kinds[k]: per_text[t] for k, t in texts.items() if t not in dup})
    flags = flag_rows(out)
    want = {5: "format", 6: "lead_silence", 7: "short", 8: "long", 9: "trail_silence"}
    check("flags.csv: wrong sample rate, short, long, silence in front and at the end are all flagged",
          all(want[kinds[k]] in flags.get(k, set()) for k in pairs if kinds[k] in want),
          {k: flags.get(k) for k in pairs if kinds[k] in want and want[kinds[k]] not in flags.get(k, set())})
    check("flags.csv: normal clips are not flagged", not any(k in flags for k in pairs if kinds[k] not in want),
          [k for k in pairs if kinds[k] not in want and k in flags][:5])
    check("flagged clips were still saved", all((out / pairs[k]["audio"]).is_file() for k in flags))
    srv.faults = False
    rc, text = run(base)
    outputs.append(text)
    check("next run retries only the failed ones and finishes", rc == 0 and len(read_pairs(out)) == n and
          "failed:              0" in text, text[-500:])
    check("flags.csv keeps the earlier flags", len(flag_rows(out)) == len(flags))
    srv.shutdown()

    # ------------------------------------------------------------------ G
    print("\nG. 429 with Retry-After (server limit 4x lower than --rpm)")
    srv = mock.MockServer(port=0, limit=30, window=6.0).start()
    out = work / "G"
    base = ["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200, "--limit-records", 25]
    rc, text = run(base)
    outputs.append(text)
    limited = sum(1 for e in srv.log if e["status"] == 429)
    scope = sum(len(r["sentences"]) for r in records if r["id"] in order[:25])
    check("finishes despite 429s (%d sentences, %d requests, %d were 429)" % (scope, len(srv.log), limited),
          rc == 0 and len(read_pairs(out)) == scope and limited > 0, (rc, limited))
    check("few 429s (%d of %d requests)" % (limited, len(srv.log)), limited <= 0.25 * len(srv.log), limited)
    early = sum(1 for e in srv.log if e["status"] == 429 for o in srv.log
                if e["time"] + 0.3 < o["time"] < e["time"] + e["retry_after"] - 0.3)
    check("Retry-After respected: nothing sent while told to wait (%d early requests)" % early, early == 0, early)
    check("429 notice printed", "rate limit reply (429)" in text and "Retry-After" in text, text[-300:])
    srv.shutdown()
    srv = mock.MockServer(port=0, limit=30, window=6.0, retry_after_header=False).start()
    out = work / "G2"
    rc, text = run(["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200,
                    "--limit-records", 12])
    outputs.append(text)
    scope2 = sum(len(r["sentences"]) for r in records if r["id"] in order[:12])
    limited = sum(1 for e in srv.log if e["status"] == 429)
    check("429 without Retry-After: backs off and still finishes (%d sentences, %d were 429)" % (scope2, limited),
          rc == 0 and len(read_pairs(out)) == scope2 and (limited > 0) == (scope2 > 30) and
          ("no Retry-After" in text) == (limited > 0), (rc, limited, text[-300:]))
    check("no failures recorded", read_lines(out / "failures.jsonl") == [])
    check("Retry-After parsing (seconds and HTTP date)",
          cli.retry_after_seconds({"Retry-After": "7"}) == 7.0 and cli.retry_after_seconds({}) is None and
          cli.retry_after_seconds({"Retry-After": "Wed, 21 Oct 2015 07:28:00 GMT"}) == 0.0)
    srv.shutdown()

    # ------------------------------------------------------------------ H
    print("\nH. 402 out of credits, 403 bad key")
    srv = mock.MockServer(port=0, credit_chars=3000).start()
    out = work / "H"
    base = ["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200]
    rc, text = run(base)
    outputs.append(text)
    statuses = [e["status"] for e in srv.log]
    after = len(statuses) - statuses.index(402) - 1 if 402 in statuses else -1
    check("402 stops the run at once (exit 2, %d more requests were already in flight)" % after,
          rc == 2 and 0 <= after <= 5, (rc, after))
    check("says clearly it is out of credits", "RUN STOPPED" in text and "OUT OF CREDITS" in text, text[-400:])
    part = len(read_pairs(out))
    check("clips finished before the stop are kept (%d)" % part, 0 < part < n and
          read_lines(out / "failures.jsonl") == [], part)
    srv.credit_chars = None
    rc, text = run(base)
    check("after topping up, the same command resumes and finishes", rc == 0 and len(read_pairs(out)) == n)
    srv.shutdown()

    srv = mock.MockServer(port=0).start()
    out = work / "H2"
    rc, text = run(["--manifest", manifest, "--out", out, "--api-url", srv.url, "--rpm", 1200], key="bad-key")
    outputs.append(text)
    check("403 stops the run at once (exit 2, %d requests)" % len(srv.log), rc == 2 and len(srv.log) <= 5, rc)
    check("says clearly the key was rejected", "RUN STOPPED" in text and "API KEY REJECTED" in text, text[-400:])
    check("nothing recorded as done or failed", read_pairs(out) == [] and read_lines(out / "failures.jsonl") == [])
    srv.shutdown()

    # ------------------------------------------------------------------ I
    print("\nI. The key never appears anywhere")
    leaked = [str(p) for p in work.rglob("*") if p.is_file() and p.suffix != ".wav"
              and KEY.encode() in p.read_bytes()]
    check("not in any output file", not leaked, leaked)
    check("not in anything printed", not any(KEY in t for t in outputs))
    check("not in the script", KEY not in SCRIPT.read_text(encoding="utf-8") and
          "api-subscription-key\": \"" not in SCRIPT.read_text(encoding="utf-8"))

    failed = [name for name, ok in results if not ok]
    print("\n%d checks, %d passed, %d failed" % (len(results), len(results) - len(failed), len(failed)))
    for name in failed:
        print("  FAILED: " + name)
    if not opts.keep:
        shutil.rmtree(work, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
