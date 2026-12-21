# Streaming container

The submitted system: the fine-tuned checkpoint served as a WebSocket service, in one Enroot image.

| File | What it is |
|---|---|
| `server.py` | The server: `/ws` and `/health` on port 8000 |
| `rc` | The container's start-up script; it becomes `/etc/rc` |
| `setup_image.sh` | Fills a fresh container: Python packages, model files, server, `/etc/rc` |
| `test_client.py` | Plays the evaluation's side of the protocol and checks every rule |
| `fake_backend.py` | A stand-in for the model, for protocol tests without a GPU; not in the image (see the last section for why it is kept) |
| `requirements.txt` | The Python packages of the image, as `setup_image.sh` installs them; the test without a GPU needs only `aiohttp` |

## How the rules are met

| Rule (problem statement 5.1, 6 and the organisers' notes) | Where |
|---|---|
| Default entrypoint starts the server on port 8000, path `/ws` | `rc` runs `server.py`; `S2S_PORT` defaults to 8000 |
| `GET /health` returns 200 within 300 s of start-up | 503 while the model loads, 200 once it is loaded and warmed up |
| Server accepts the connection within 10 s | `/ws` accepts at once, even while loading |
| Input: `session_start`, then 80 ms PCM frames, `input_end`, then silence | `run_session`; audio is cut into 3,840-byte frames whatever size the pieces arrive in |
| The server never holds the client back (a frame late by 1 s fails) | A reader task takes every message off the socket immediately; the model works from a queue |
| Output: raw PCM, mono 24 kHz 16-bit, at most 1 s per frame | One 80 ms frame per model step, sent as soon as it exists |
| No take-backs | Frames are sent once, in order; nothing is revised |
| The only text frame is one `session_complete`, and nothing follows it | Sent once at the end; after it the server only reads until the client closes |
| `session_complete` within 30 s of `input_end` | Sent when the model emits its end token; at the latest 25 s after `input_end` arrived (`S2S_MAX_TAIL_SECONDS`), or after 8 s without a new word (`S2S_IDLE_END_SECONDS`). The limits count from the arrival of `input_end`, even if the model is behind |
| A session that closes early fails on every metric | If a model step fails, the session goes quiet, keeps reading, and still ends with `session_complete` after `input_end` |
| One session at a time, 2 s apart | A lock; model and codec state are reset at the start of every session |
| No network at evaluation, home not mounted | Every model file is under `/opt/model`; `rc` sets `HF_HUB_OFFLINE=1`; the loader is given paths only |
| The checkpoint does the translation; causal | Each frame goes through the codec and one model step; no recogniser, translator or synthesiser, and no look-ahead |

Design choices that follow from our measurements of the base checkpoint:
- Two frames of silence are fed before the first real frame, as Kyutai's offline runner does. This
  is the setting all our scores were measured with.
- After `input_end` the first following frame carries the end-of-input marker (all 16 Hindi
  codebooks set to 2048), and the model's end token is honoured only after that.

## 1. Test the server before building anything (inside a GPU job)

```bash
source ~/env.sh
mkdir -p ~/models/serve
ln -sf ~/models/hibiki-zero/config.json ~/models/serve/config.json
ln -sf ~/models/sarvam-base/model.safetensors ~/models/serve/model.safetensors
ln -sf "$HOME/models/hibiki-zero/mimi-pytorch-e351c8d8@125.safetensors" ~/models/serve/mimi.safetensors
ln -sf ~/models/hibiki-zero/tokenizer_spm_48k_multi6_2.model ~/models/serve/tokenizer.model

# other teams share the node, so this manual test runs with a token, on localhost only, and on a
# port of its own (port 8000 is used only inside the container)
export S2S_TEST_TOKEN=$(python -c "import secrets; print(secrets.token_hex(8))")
S2S_PORT=18477 S2S_MODEL_DIR=~/models/serve S2S_HOST=127.0.0.1 HF_HUB_OFFLINE=1 python ~/code/container/server.py > ~/server.log 2>&1 &
sleep 60; tail -2 ~/server.log                         # wait for "model ready"
python ~/code/container/test_client.py --wav ~/rec-003997.wav --sessions 2 --token $S2S_TEST_TOKEN \
       --url ws://127.0.0.1:18477/ws --health http://127.0.0.1:18477/health --out ~/server_test.wav
kill %1
```

Every rule should print PASS, and the English should start about 4 s after the Hindi, as in the
offline run. The client rebuilds the playback as the evaluation does (a frame starts when it arrives
or when the previous one ends, whichever is later) and reports every gap a late frame left. The
saved WAV is what a listener would hear.

## 2. Build the image

One job per team is allowed. With no job running:

```bash
srun --gres=gpu:1 --cpus-per-task=16 --mem=128G      --container-image=nvidia/cuda:12.4.1-base-ubuntu22.04      --container-remap-root --container-writable --container-mount-home      --container-save=/mnt/localssd/$USER/2477.sqsh      --pty bash
```

Inside a job that is already held, replace the three resource options with
`--jobid=<job id> --overlap`.

The shell that opens is root inside the container, and the home folder is mounted at `/root`:

```bash
bash /root/code/container/setup_image.sh /root
ls -l /etc/rc; head -4 /etc/rc        # our start-up script, not the base image's
exit
```

On `exit` the container is written to the `.sqsh` file (about 14 GB; the mounted home folder is
not part of it). Without settings `setup_image.sh` packs the base checkpoint. For the fine-tuned model, the
weights and their config are given before it runs; the submitted image was built with

```bash
MODEL_WEIGHT=/root/models/final/model.safetensors CONFIG=/root/models/final/config.json bash /root/code/container/setup_image.sh /root
```

(`LORA_WEIGHT=<adapter.safetensors>` with a `CONFIG` that says `"lora": true` packs an unmerged adapter
instead.) `models/final/config.json` is `../configs/final_config.json`: the text stream is sampled at
temperature 0.5 with top-k 25.

## 3. Run the organisers' check, then place the file

`container_check.zip` (problem statement, section 6) holds `container_check.py`, the reference
client `s2st_client.py` and three clips. It needs `pip install websockets`. It has two modes.

Protocol only, against a server started by hand. No token can be passed to it, so the server and
the check run together inside a private network namespace that nothing else on the node can reach:

```bash
unset S2S_TEST_TOKEN
unshare -rnm sh -c "ip link set lo up && exec unshare --user --map-user=$(id -u) --map-group=$(id -g) bash"
# now inside the private namespace:
NO_TORCH_COMPILE=1 S2S_MODEL_DIR=~/models/serve HF_HUB_OFFLINE=1 python ~/code/container/server.py > ~/server.log 2>&1 &
sleep 30; tail -2 ~/server.log
python ~/check/container_check/container_check.py --url ws://127.0.0.1:8000/ws --out-dir ~/check_url_out
kill %1; exit
```

The image itself, started as the evaluation starts it (no network, home not mounted, `/etc/rc`):

```bash
python ~/check/container_check/container_check.py --sqsh /mnt/localssd/$USER/2477.sqsh --out-dir ~/check_sqsh_out
cp /mnt/localssd/$USER/2477.sqsh ~/submission/2477.sqsh        # a real file, not a link
du -sh ~                                                       # keep the home folder under 80 GB
```

Run it in a shell of the GPU job that is already held, or as a job of its own with
`srun --gres=gpu:1 --cpus-per-task=16 --mem=128G python ...` when no other job is running.

`~/submission/2477.sqsh` at the deadline is the submission. The end-term upload carries only
`container/container_info.txt`, one line giving that path.

## The stand-in model (`fake_backend.py`)

**Why it is here.** It was written to test the server's protocol handling without a GPU, before the real
model ever ran inside it: the stand-in plays a 440 Hz tone instead of translating, so every rule of the
protocol (frame sizes and pacing, the time limits, the single `session_complete`, disconnects, start-up)
can be checked in seconds on any machine.

**Why it was not removed.** `server.py` is kept exactly as it was copied into the submitted image
(`setup_image.sh` copies it to `/opt/app/server.py`), and that file still has the `S2S_BACKEND=fake`
option that loads this stand-in. Removing `fake_backend.py` would leave the server naming a file that does
not exist; editing `server.py` would make it differ from the one in the image. The stand-in itself is
**not** in the image and is never loaded there: the image runs the default, `S2S_BACKEND=hibiki`.

**How to run the protocol test with it** (no GPU, no model files; only `pip install aiohttp`):

```bash
S2S_BACKEND=fake S2S_PORT=18477 S2S_HOST=127.0.0.1 python server.py &
python test_client.py --wav <any 24 kHz mono Hindi WAV> --sessions 2 \
       --url ws://127.0.0.1:18477/ws --health http://127.0.0.1:18477/health
kill %1
```

Environment variables make the stand-in misbehave on purpose: `FAKE_LOAD_SECONDS` (slow start-up),
`FAKE_STEP_SECONDS` (time per frame; above 0.08 it is slower than real time), `FAKE_TAIL_FRAMES` (frames it
keeps speaking after the input ends), `FAKE_NEVER_END=1` (never reports the end, to test the time limits)
and `FAKE_FAIL_AT=<step>` (a model step that raises an error).
