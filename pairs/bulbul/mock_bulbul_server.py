#!/usr/bin/env python3
"""Local stand-in for the Sarvam text-to-speech API, for testing bulbul_tts.py without real calls.

    python mock_bulbul_server.py                 # listens on http://127.0.0.1:8765/text-to-speech
    python mock_bulbul_server.py --faults        # also injects errors and odd clips

It is strict about the request: the body must hold exactly the seven fields of the fixed settings,
with exactly those values, and an api-subscription-key header. It answers with a 24 kHz mono 16-bit
WAV (a plain tone) whose length is 0.0516 s per character, as base64 in {"request_id", "audios"}.

Special keys: "bad-key" is rejected with 403.
With faults on, the kind of fault is chosen from the text itself (sha256 of the text, modulo 11):
    0 always 500            1 two 503s, then fine      2 first try hangs (client timeout)
    3 400 (permanent)       4 first try: connection dropped
    5 WAV at 22050 Hz       6 2 s of silence in front  7 clip 0.3 x expected length
    8 clip 2.6 x expected   9 1.5 s of silence at the end      10 normal
"""
import argparse
import array
import base64
import hashlib
import io
import json
import math
import sys
import threading
import time
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

EXPECTED = {"model": "bulbul:v3", "speaker": "shubh", "language_code": "en-IN",
            "speech_sample_rate": 24000, "pace": 1.0, "temperature": 0.6}
SECONDS_PER_CHAR = 0.0516
FAULT_KINDS = 11
_PERIOD = array.array("h", [int(8000 * math.sin(2 * math.pi * i / 120)) for i in range(120)])


def fault_kind(text):
    return int(hashlib.sha256(text.encode("utf-8")).hexdigest()[:8], 16) % FAULT_KINDS


def make_wav(seconds, rate=24000, lead=0.05, trail=0.05):
    n = max(1, int(round(seconds * rate)))
    n_lead, n_trail = int(lead * rate), int(trail * rate)
    if n_lead + n_trail >= n:
        n_lead = n_trail = 0
    tone = n - n_lead - n_trail
    samples = array.array("h", [0]) * n_lead + (_PERIOD * (tone // 120 + 1))[:tone] + array.array("h", [0]) * n_trail
    if sys.byteorder == "big":
        samples.byteswap()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())
    return buf.getvalue()


class MockServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, port=8765, limit=None, window=60.0, faults=False, credit_chars=None,
                 hang_seconds=4.0, retry_after_header=True):
        super().__init__(("127.0.0.1", port), Handler)
        self.limit, self.window = limit, window          # at most `limit` accepted requests per `window` s
        self.faults, self.credit_chars = faults, credit_chars
        self.hang_seconds, self.retry_after_header = hang_seconds, retry_after_header
        self.lock = threading.Lock()
        self.accepted_times = []
        self.attempts = {}
        self.used_chars = 0
        self.log = []                                    # one dict per request

    @property
    def url(self):
        return "http://127.0.0.1:%d/text-to-speech" % self.server_address[1]

    def start(self):
        threading.Thread(target=self.serve_forever, daemon=True).start()
        return self


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, status, obj, headers=None):
        data = json.dumps(obj).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            pass                                         # the client gave up (timeout test)

    def error(self, status, code, message, headers=None):
        self.reply(status, {"error": {"message": message, "code": code}}, headers)

    def do_POST(self):
        srv = self.server
        entry = {"time": time.monotonic(), "status": None, "body": None,
                 "has_key": bool(self.headers.get("api-subscription-key"))}
        with srv.lock:
            srv.log.append(entry)

        def done(status):
            entry["status"] = status

        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path != "/text-to-speech":
            done(404)
            return self.error(404, "not_found_error", "no such path")
        key = self.headers.get("api-subscription-key")
        if not key or key == "bad-key":
            done(403)
            return self.error(403, "invalid_api_key_error", "Invalid API key.")
        try:
            body = json.loads(raw.decode("utf-8"))
            assert isinstance(body, dict)
        except Exception:
            done(400)
            return self.error(400, "invalid_request_error", "body is not a JSON object")
        entry["body"] = body
        text = body.get("text")
        settings = {k: v for k, v in body.items() if k != "text"}
        if settings != EXPECTED or any(type(settings[k]) is not type(EXPECTED[k]) for k in EXPECTED):
            done(400)
            return self.error(400, "invalid_request_error",
                              "settings differ from the fixed ones: got %s" % json.dumps(settings, sort_keys=True))
        if not isinstance(text, str) or not 1 <= len(text) <= 2500:
            done(400)
            return self.error(400, "invalid_request_error", "text must be 1 to 2500 characters")

        with srv.lock:
            now = time.monotonic()
            if srv.limit is not None:
                srv.accepted_times = [t for t in srv.accepted_times if now - t < srv.window]
                if len(srv.accepted_times) >= srv.limit:
                    wait = srv.window - (now - srv.accepted_times[0])
                    done(429)
                    entry["retry_after"] = int(math.ceil(wait))
                    headers = {"Retry-After": str(int(math.ceil(wait)))} if srv.retry_after_header else None
                    return self.error(429, "rate_limit_exceeded_error", "Rate limit exceeded", headers)
                srv.accepted_times.append(now)
            if srv.credit_chars is not None and srv.used_chars + len(text) > srv.credit_chars:
                done(402)
                return self.error(402, "insufficient_quota_error", "No credits available.")
            attempt = srv.attempts[text] = srv.attempts.get(text, 0) + 1
            request_no = len(srv.log)

        kind = fault_kind(text) if srv.faults else 10
        factor, rate, lead, trail = 1.0, 24000, 0.05, 0.05
        if kind == 0:
            done(500)
            return self.error(500, "internal_server_error", "mock: always fails")
        if kind == 1 and attempt <= 2:
            done(503)
            return self.error(503, "model_overloaded", "mock: overloaded")
        if kind == 2 and attempt == 1:
            done("hang")
            time.sleep(srv.hang_seconds)
            return self.error(504, "gateway_timeout_error", "mock: too slow")
        if kind == 3:
            done(400)
            return self.error(400, "invalid_request_error", "mock: rejected text")
        if kind == 4 and attempt == 1:
            done("drop")
            self.close_connection = True
            return None
        if kind == 5:
            rate = 22050
        elif kind == 6:
            lead = 2.0
        elif kind == 7:
            factor = 0.3
        elif kind == 8:
            factor = 2.6
        elif kind == 9:
            trail = 1.5
        seconds = SECONDS_PER_CHAR * len(text) * factor
        if kind == 6:
            seconds += lead
        if kind == 9:
            seconds += trail
        with srv.lock:
            srv.used_chars += len(text)
        done(200)
        wav = make_wav(seconds, rate, lead, trail)
        return self.reply(200, {"request_id": "mock-%06d" % request_no,
                                "audios": [base64.b64encode(wav).decode("ascii")]})


def main():
    p = argparse.ArgumentParser(description="Local mock of the Sarvam text-to-speech API.")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--rpm", type=int, default=None, help="answer 429 above this many requests per minute")
    p.add_argument("--faults", action="store_true", help="inject errors and odd clips (see the top of this file)")
    p.add_argument("--credit-chars", type=int, default=None, help="answer 402 after this many characters")
    args = p.parse_args()
    server = MockServer(args.port, limit=args.rpm, faults=args.faults, credit_chars=args.credit_chars)
    print("Mock Bulbul API on %s  (Ctrl+C to stop)" % server.url, flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
