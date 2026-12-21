"""Streaming Hindi to English speech-to-speech server (problem statement section 5.1).

One WebSocket connection is one session:

    client -> server   text    {"type": "session_start", "session_id": ..., "sample_rate": 24000,
                                "encoding": "pcm_s16le", "source_language": "hi", "target_language": "en"}
    client -> server   binary  Hindi audio, raw PCM, 80 ms per frame (3,840 bytes), in real time
    client -> server   text    {"type": "input_end", "session_id": ..., "valid_samples": N}
    client -> server   binary  silent 80 ms frames, until session_complete arrives
    server -> client   binary  English audio, raw PCM mono 24 kHz 16-bit, 80 ms per frame
    server -> client   text    {"type": "session_complete", "session_id": ...}   exactly once, last

The fine-tuned checkpoint does the whole translation: each 80 ms of Hindi goes through the codec
and one step of the model, and the 80 ms of English it produces is sent back at once. Nothing is
recognised, translated or synthesised outside the checkpoint, and no future audio is used.

Endpoints: GET /health (200 once the model is loaded) and /ws, on port 8000.

Settings, all optional environment variables:
    S2S_MODEL_DIR          folder with config.json, model.safetensors, mimi.safetensors,
                           tokenizer.model and, for a LoRA model, lora.safetensors   (/opt/model)
    S2S_PORT, S2S_HOST     8000, 0.0.0.0
    S2S_MAX_TAIL_SECONDS   session_complete is sent at the latest this long after input_end (25;
                           the rule allows 30)
    S2S_IDLE_END_SECONDS   after input_end, this long without a new word ends the session (8)
    S2S_TEST_TOKEN         when set, /ws and /health need ?token=...; for our own tests on a
                           shared machine only, never set in the submitted container
    S2S_BACKEND            "hibiki" (default) or "fake" (protocol tests without a GPU)
"""
import asyncio
import concurrent.futures
import json
import logging
import math
import os
import sys
import time

from aiohttp import WSMsgType, web

SAMPLE_RATE = 24000
FRAME_SAMPLES = 1920                 # 80 ms
FRAME_BYTES = FRAME_SAMPLES * 2      # 16-bit mono

PORT = int(os.environ.get("S2S_PORT", "8000"))
HOST = os.environ.get("S2S_HOST", "0.0.0.0")
MAX_TAIL = float(os.environ.get("S2S_MAX_TAIL_SECONDS", "25"))
IDLE_END = float(os.environ.get("S2S_IDLE_END_SECONDS", "8"))
TEST_TOKEN = os.environ.get("S2S_TEST_TOKEN", "")
SILENCE_AFTER = 0.24                 # after input_end, step on silence of our own if none arrives for this long

log = logging.getLogger("s2s")


class HibikiBackend:
    """The checkpoint, its codec and tokenizer. Every method runs on the one model thread."""

    def __init__(self):
        d = os.environ.get("S2S_MODEL_DIR", "/opt/model")
        self.config = os.path.join(d, "config.json")
        self.weights = os.path.join(d, "model.safetensors")
        self.mimi_path = os.path.join(d, "mimi.safetensors")
        self.tokenizer_path = os.path.join(d, "tokenizer.model")
        lora = os.path.join(d, "lora.safetensors")
        self.lora = lora if os.path.exists(lora) else None
        self.input_ended = False

    def load(self):
        import torch
        from moshi.models import LMGen, loaders
        from moshi.run_inference import get_condition_tensors

        for path in (self.config, self.weights, self.mimi_path, self.tokenizer_path):
            if not os.path.exists(path):
                raise FileNotFoundError(path)
        self.torch = torch
        # every file is given by path, so nothing is fetched; the first argument is only a label
        info = loaders.CheckpointInfo.from_hf_repo(
            "local/checkpoint", self.weights, self.mimi_path, self.tokenizer_path,
            lora_weights=self.lora, config_path=self.config)
        self.mimi = info.get_mimi(device="cuda")
        tokenizer = info.get_text_tokenizer()
        lm = info.get_moshi(device="cuda", dtype=torch.bfloat16, fuse_lora=True)
        condition = get_condition_tensors(info.model_type, lm, batch_size=1, cfg_coef=1)
        self.lm_gen = LMGen(lm, cfg_coef=1, condition_tensors=condition, **info.lm_gen_config)
        self.pad, self.eos = tokenizer.pad_id(), tokenizer.eos_id()
        frame = int(self.mimi.sample_rate / self.mimi.frame_rate)
        if self.mimi.sample_rate != SAMPLE_RATE or frame != FRAME_SAMPLES:
            raise RuntimeError(f"codec frame is {frame} samples at {self.mimi.sample_rate} Hz, expected 1920 at 24000")
        with torch.no_grad():
            # codes of silence, fed before the first real frame exactly as the offline runner does
            self.warm = self.mimi.encode(torch.zeros(1, 1, frame * self.lm_gen.max_delay, device="cuda"))
            self.mimi.streaming_forever(1)
            self.lm_gen.streaming_forever(1)
            self.start_session()
            for _ in range(12):               # first steps compile and allocate; do that before any session
                self.step(bytes(FRAME_BYTES), False)
            self.start_session()
            torch.cuda.synchronize()

    def start_session(self):
        with self.torch.no_grad():
            self.mimi.reset_streaming()
            self.lm_gen.reset_streaming()
            for k in range(self.warm.shape[-1]):
                self.lm_gen.step(self.warm[:, :, k:k + 1])
        self.input_ended = False

    def step(self, pcm, end_of_input):
        """One 80 ms frame in. Returns (80 ms of English PCM or None, a word started, the model has finished)."""
        torch = self.torch
        with torch.no_grad():
            wav = torch.frombuffer(bytearray(pcm), dtype=torch.int16).to("cuda").float().div_(32768.0).view(1, 1, -1)
            codes = self.mimi.encode(wav)
            if end_of_input:
                # the marker that tells the model the speaker has stopped
                codes = torch.full_like(codes, self.mimi.cardinality)
                self.input_ended = True
            tokens = self.lm_gen.step(codes)
            if tokens is None:
                return None, False, False
            text = int(tokens[0, 0, 0])
            if text == self.eos and self.input_ended:
                return None, False, True
            out = self.mimi.decode(tokens[:, 1:])
            pcm_out = (out[0, 0].clamp(-1.0, 1.0) * 32767.0).round().to(torch.int16).cpu().numpy().tobytes()
            return pcm_out, text > self.pad and text != self.eos, False


def make_backend():
    name = os.environ.get("S2S_BACKEND", "hibiki")
    if name == "fake":
        from fake_backend import FakeBackend
        return FakeBackend()
    return HibikiBackend()


def allowed(request):
    return not TEST_TOKEN or request.query.get("token") == TEST_TOKEN


async def health(request):
    if not allowed(request):
        return web.Response(status=401, text="token required")
    if request.app["ready"].is_set():
        return web.Response(text="ok")
    return web.Response(status=503, text="loading")


async def ws_handler(request):
    if not allowed(request):
        return web.Response(status=401, text="token required")
    ws = web.WebSocketResponse(compress=False, max_msg_size=8 * 1024 * 1024)
    await ws.prepare(request)                    # accept at once; the model may still be loading
    app = request.app
    await app["ready"].wait()
    async with app["lock"]:                      # sessions run one at a time
        try:
            await run_session(ws, app)
        except ConnectionError:
            log.info("connection lost")
        except Exception:
            log.exception("session failed")
    # outside the lock, so the next session is never kept waiting by a client that is slow to close
    if not ws.closed:
        await wait_for_close(ws)
    if not ws.closed:
        await ws.close()
    return ws


async def run_session(ws, app):
    loop = asyncio.get_running_loop()
    backend, executor = app["backend"], app["executor"]
    queue = asyncio.Queue()

    async def reader():
        # always reading, so the client is never held back while the model works; every message
        # keeps its arrival time, so the time limits count from arrival even if the model is behind
        try:
            async for msg in ws:
                if msg.type == WSMsgType.BINARY:
                    queue.put_nowait(("audio", msg.data, loop.time()))
                elif msg.type == WSMsgType.TEXT:
                    queue.put_nowait(("text", msg.data, loop.time()))
                elif msg.type == WSMsgType.ERROR:
                    break
        finally:
            queue.put_nowait(("closed", None, loop.time()))

    reader_task = asyncio.create_task(reader())
    await loop.run_in_executor(executor, backend.start_session)

    session_id = ""
    pending = bytearray()
    frames = 0
    input_end_at = None          # time input_end arrived
    mark_end = False             # the next frame carries the end-of-input marker
    last_word_at = None
    started = loop.time()
    warned_at = 0.0
    sent = 0
    broken = False                # a model step failed in this session

    async def process(frame):
        """Run one frame through the model and send what it says. True when the model has finished."""
        nonlocal frames, mark_end, last_word_at, sent, broken
        end, mark_end = mark_end, False
        if not broken:
            try:
                out, spoke, finished = await loop.run_in_executor(executor, backend.step, frame, end)
            except Exception:
                log.exception("session %s: a model step failed; nothing more is said in this session", session_id)
                broken = True
        if broken:
            # a session that closes without session_complete, or before input_end, counts as failed and
            # gets the worst value on every metric; so keep reading, and finish once the input has ended
            frames += 1
            return input_end_at is not None
        frames += 1
        if spoke:
            last_word_at = loop.time()
        if out is not None:
            await ws.send_bytes(out)
            sent += 1
        return finished

    def time_is_up():
        if input_end_at is None:
            return False
        now = loop.time()
        return now - input_end_at >= MAX_TAIL or now - max(input_end_at, last_word_at or 0.0) >= IDLE_END

    finished = False
    try:
        while not finished:
            timeout = SILENCE_AFTER if input_end_at is not None else None
            try:
                kind, data, at = await asyncio.wait_for(queue.get(), timeout)
            except asyncio.TimeoutError:
                # the client's silence stopped: keep the model moving
                kind, data, at = "audio", bytes(FRAME_BYTES), loop.time()
            if kind == "closed":
                log.info("client closed after %d frames", frames)
                return
            if kind == "text":
                try:
                    message = json.loads(data)
                except ValueError:
                    continue
                if not isinstance(message, dict):
                    continue
                if message.get("type") == "session_start":
                    session_id = str(message.get("session_id", ""))
                    if message.get("sample_rate", SAMPLE_RATE) != SAMPLE_RATE or message.get("encoding", "pcm_s16le") != "pcm_s16le":
                        log.warning("unexpected audio format in session_start: %s", data)
                elif message.get("type") == "input_end" and input_end_at is None:
                    session_id = session_id or str(message.get("session_id", ""))
                    input_end_at = at                         # when it arrived, not when it was reached
                    if pending:                               # a last frame that came short: pad it
                        pending.extend(bytes(FRAME_BYTES - len(pending)))
                        finished = await process(bytes(pending))
                        pending.clear()
                    valid = message.get("valid_samples")
                    if isinstance(valid, int) and math.ceil(valid / FRAME_SAMPLES) != frames:
                        log.info("input_end: valid_samples gives %d frames, %d were received",
                                 math.ceil(valid / FRAME_SAMPLES), frames)
                    mark_end = True
                continue
            pending.extend(data)
            while len(pending) >= FRAME_BYTES and not finished:
                frame = bytes(pending[:FRAME_BYTES])
                del pending[:FRAME_BYTES]
                finished = await process(frame)
                if not finished and time_is_up():
                    log.info("ending the session without the model's end token")
                    finished = True
            backlog = queue.qsize()
            if backlog > 25 and loop.time() - warned_at > 2.0:
                warned_at = loop.time()
                log.warning("%d messages waiting: the model is behind real time", backlog)

        await ws.send_str(json.dumps({"type": "session_complete", "session_id": session_id}))
        log.info("session %s complete: %d frames in, %d frames out, %.1f s", session_id, frames, sent, loop.time() - started)
    finally:
        reader_task.cancel()
        try:
            await reader_task
        except (asyncio.CancelledError, Exception):
            pass


async def wait_for_close(ws, seconds=10.0):
    """Nothing may follow session_complete: read and drop what the client still sends until it closes."""
    async def drain():
        async for _ in ws:
            pass
    try:
        await asyncio.wait_for(drain(), seconds)
    except (asyncio.TimeoutError, ConnectionError):
        pass


async def on_startup(app):
    app["ready"] = asyncio.Event()
    app["lock"] = asyncio.Lock()
    app["executor"] = concurrent.futures.ThreadPoolExecutor(max_workers=1, thread_name_prefix="model")
    app["backend"] = make_backend()

    async def load():
        t = time.time()
        try:
            await asyncio.get_running_loop().run_in_executor(app["executor"], app["backend"].load)
        except Exception:
            log.exception("the model could not be loaded")
            os._exit(1)
        app["ready"].set()
        log.info("model ready in %.0f s", time.time() - t)

    app["loader"] = asyncio.create_task(load())


def main():
    logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s %(message)s")
    app = web.Application()
    app.on_startup.append(on_startup)
    app.router.add_get("/health", health)
    app.router.add_get("/ws", ws_handler)
    web.run_app(app, host=HOST, port=PORT, access_log=None, print=None)


if __name__ == "__main__":
    main()
