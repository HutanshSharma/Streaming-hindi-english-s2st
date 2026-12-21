"""Play the organisers' side of the streaming protocol against a running server and check every rule.

It sends a Hindi WAV in real time exactly as section 5.1 describes (session_start, 80 ms frames,
input_end with valid_samples, then silent frames until session_complete), records what comes
back, and reports pass or fail for each rule:

    accept      the server accepts the connection within 10 seconds
    reading     no frame was held up more than 1 second past its scheduled time
    frames      every server frame is raw 16-bit PCM of at most 1 second
    text        the only text frame is one session_complete with the right session_id
    last        nothing follows session_complete
    finish      session_complete arrives within 30 seconds of input_end
    open        the server does not close the connection before session_complete

It also prints when the English started and ended on the playback timeline, and can save it.

usage:
    python test_client.py --wav clip.wav [--out english.wav] [--sessions 2] [--token T]
        [--url ws://127.0.0.1:8000/ws] [--health http://127.0.0.1:8000/health]
"""
import argparse
import asyncio
import json
import struct
import sys
import time
import wave

import aiohttp

SAMPLE_RATE = 24000
FRAME_SAMPLES = 1920
FRAME_BYTES = FRAME_SAMPLES * 2
FRAME_SECONDS = 0.08


def read_wav(path):
    with wave.open(path) as w:
        if (w.getframerate(), w.getnchannels(), w.getsampwidth()) != (SAMPLE_RATE, 1, 2):
            raise SystemExit(f"{path}: needs to be mono 16-bit 24 kHz")
        return w.readframes(w.getnframes())


def loudness(frame):
    n = len(frame) // 2
    if n == 0:
        return 0.0
    samples = struct.unpack(f"<{n}h", frame[:n * 2])
    return (sum(s * s for s in samples) / n) ** 0.5 / 32768.0


async def one_session(http, a, pcm, session_id):
    """Run one session. Returns (results, playback PCM)."""
    valid = len(pcm) // 2
    frames = [pcm[i:i + FRAME_BYTES] for i in range(0, len(pcm), FRAME_BYTES)]
    frames[-1] = frames[-1] + bytes(FRAME_BYTES - len(frames[-1]))          # the last frame is zero-padded
    res = {"accept": None, "reading": True, "frames": True, "text": True, "last": True, "finish": None, "open": True}
    notes = []

    t_connect = time.monotonic()
    try:
        ws = await asyncio.wait_for(http.ws_connect(a.url + a.query, max_msg_size=0, compress=0, autoping=True), 10.0)
    except Exception as e:
        res["accept"] = False
        notes.append(f"could not connect: {e!r}")
        return res, notes, b""
    accept_seconds = time.monotonic() - t_connect
    res["accept"] = accept_seconds <= 10.0

    received = []            # (arrival time, bytes)
    state = {"complete_at": None, "input_end_at": None, "worst_delay": 0.0, "closed_early": False, "after": 0}
    t0 = time.monotonic()
    await ws.send_str(json.dumps({"type": "session_start", "session_id": session_id, "sample_rate": SAMPLE_RATE,
                                  "encoding": "pcm_s16le", "source_language": "hi", "target_language": "en"}))

    async def sender():
        k = 0
        while state["complete_at"] is None and not ws.closed:
            scheduled = t0 + k * FRAME_SECONDS
            now = time.monotonic()
            if scheduled > now:
                await asyncio.sleep(scheduled - now)
            if state["complete_at"] is not None or ws.closed:
                break
            if a.chunk_bytes and k < len(frames):                 # same audio, sent in pieces of another size
                data = frames[k]
                for i in range(0, len(data), a.chunk_bytes):
                    await ws.send_bytes(data[i:i + a.chunk_bytes])
            else:
                await ws.send_bytes(frames[k] if k < len(frames) else bytes(FRAME_BYTES))
            state["worst_delay"] = max(state["worst_delay"], time.monotonic() - scheduled)
            k += 1
            if k == len(frames):
                await ws.send_str(json.dumps({"type": "input_end", "session_id": session_id, "valid_samples": valid}))
                state["input_end_at"] = time.monotonic()
            if state["input_end_at"] and time.monotonic() - state["input_end_at"] > 40:
                break

    async def receiver():
        async for msg in ws:
            now = time.monotonic()
            if state["complete_at"] is not None:
                state["after"] += 1
                continue
            if msg.type == aiohttp.WSMsgType.BINARY:
                if len(msg.data) % 2 or len(msg.data) > SAMPLE_RATE * 2 or len(msg.data) == 0:
                    res["frames"] = False
                    notes.append(f"a frame of {len(msg.data)} bytes")
                received.append((now, msg.data))
            elif msg.type == aiohttp.WSMsgType.TEXT:
                try:
                    m = json.loads(msg.data)
                except ValueError:
                    m = None
                if isinstance(m, dict) and m.get("type") == "session_complete" and m.get("session_id") == session_id:
                    state["complete_at"] = now
                else:
                    res["text"] = False
                    notes.append(f"unexpected text frame: {msg.data[:80]!r}")
            elif msg.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                break
        if state["complete_at"] is None:
            state["closed_early"] = True

    send_task = asyncio.create_task(sender())
    recv_task = asyncio.create_task(receiver())
    await send_task
    # after session_complete, listen a little longer: nothing may follow it
    if state["complete_at"] is not None:
        try:
            await asyncio.wait_for(asyncio.shield(recv_task), 1.5)
        except asyncio.TimeoutError:
            pass
    await ws.close()
    try:
        await asyncio.wait_for(recv_task, 5.0)
    except asyncio.TimeoutError:
        recv_task.cancel()

    res["reading"] = state["worst_delay"] <= 1.0
    res["last"] = state["after"] == 0
    res["open"] = not state["closed_early"]
    if state["complete_at"] is None:
        res["finish"] = False
        notes.append("no session_complete")
    elif state["input_end_at"] is None:
        res["finish"] = False
        notes.append("session_complete arrived before input_end was sent")
    else:
        res["finish"] = state["complete_at"] - state["input_end_at"] <= 30.0

    # playback timeline: a frame starts when it arrives or when the previous one ends, whichever is later
    playback = bytearray()
    cursor = 0.0
    first_sound = last_sound = None
    late = []                # seconds of silence heard because a frame arrived after the previous one ended
    for n, (arrived, data) in enumerate(received):
        start = max(arrived - t0, cursor)
        if n and start - cursor > 0.001:
            late.append(start - cursor)
        gap = int(round(start * SAMPLE_RATE)) * 2 - len(playback)
        if gap > 0:
            playback.extend(bytes(gap))                        # silence until this frame starts
        playback.extend(data)
        end = start + len(data) / 2 / SAMPLE_RATE
        for i in range(0, len(data), FRAME_BYTES):
            if loudness(data[i:i + FRAME_BYTES]) > 0.01:
                t = start + i / 2 / SAMPLE_RATE
                first_sound = t if first_sound is None else first_sound
                last_sound = t + FRAME_SECONDS
        cursor = end
    hindi = valid / SAMPLE_RATE
    notes.append(f"accepted in {accept_seconds:.2f} s; {len(frames)} frames sent ({hindi:.2f} s of Hindi); "
                 f"worst send delay {state['worst_delay'] * 1000:.0f} ms; {len(received)} frames received")
    if first_sound is not None:
        notes.append(f"English audible from {first_sound:.2f} s to {last_sound:.2f} s "
                     f"({last_sound - hindi:+.2f} s against the end of the Hindi)")
    else:
        notes.append("no audible English was received")
    if late:
        notes.append(f"{len(late)} frames arrived late and left a gap: {sum(late) * 1000:.0f} ms of silence in all, "
                     f"longest {max(late) * 1000:.0f} ms")
    else:
        notes.append("no frame arrived late: the playback has no gaps")
    if state["complete_at"] and state["input_end_at"]:
        notes.append(f"session_complete {state['complete_at'] - state['input_end_at']:.2f} s after input_end")
    return res, notes, bytes(playback)


async def main_async(a):
    pcm = read_wav(a.wav)
    if a.seconds:
        pcm = pcm[:int(a.seconds * SAMPLE_RATE) * 2]
    ok = True
    async with aiohttp.ClientSession() as http:
        try:
            async with http.get(a.health + a.query, timeout=aiohttp.ClientTimeout(total=10)) as r:
                print(f"health: HTTP {r.status}")
                ok = ok and r.status == 200
        except Exception as e:
            print(f"health: failed ({e!r})")
            ok = False
        for n in range(a.sessions):
            if n:
                await asyncio.sleep(2.0)                       # sessions come one at a time, 2 seconds apart
            sid = f"s-{n + 1:04d}"
            res, notes, playback = await one_session(http, a, pcm, sid)
            print(f"\nsession {sid}")
            for rule, passed in res.items():
                print(f"  {'PASS' if passed else 'FAIL'}  {rule}")
                ok = ok and bool(passed)
            for line in notes:
                print("  " + line)
            if a.out and playback:
                path = a.out if a.sessions == 1 else a.out.replace(".wav", f"_{n + 1}.wav")
                with wave.open(path, "wb") as w:
                    w.setnchannels(1)
                    w.setsampwidth(2)
                    w.setframerate(SAMPLE_RATE)
                    w.writeframes(playback)
                print(f"  playback saved to {path}")
    print("\nRESULT:", "PASS" if ok else "FAIL")
    return ok


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--wav", required=True, help="Hindi input, mono 16-bit 24 kHz")
    p.add_argument("--url", default="ws://127.0.0.1:8000/ws")
    p.add_argument("--health", default="http://127.0.0.1:8000/health")
    p.add_argument("--out", help="save the English as it would be played back")
    p.add_argument("--sessions", type=int, default=1)
    p.add_argument("--seconds", type=float, default=0, help="use only the first N seconds of the WAV")
    p.add_argument("--token", default="", help="test token, when the server was started with S2S_TEST_TOKEN")
    p.add_argument("--chunk-bytes", type=int, default=0, help="send each frame in pieces of this size (robustness test)")
    a = p.parse_args()
    a.query = f"?token={a.token}" if a.token else ""
    sys.exit(0 if asyncio.run(main_async(a)) else 1)


if __name__ == "__main__":
    main()
