"""demo.py, the demo server: the submitted server, unchanged, plus the model's English text stream.

This file does not copy or edit server.py. It imports the server.py that is inside the image
(/opt/app/server.py) and adds one thing around it: every text token the model writes in a step is
also sent to the client, right after that step's 80 ms of English audio, as

    server -> client   text    {"type": "text", "session_id": ..., "frame": k, "text": " April"}

where k counts the English audio frames sent so far in the session (the token belongs to frame
k - 1, the one just sent). The audio, the weights, the sampling settings, the time limits and
every other message are exactly those of the submitted server; a client that ignores unknown
messages (the evaluation's would) sees no difference.

For the live demo only. Run it inside the submitted image with this file mounted, for example

    enroot start ... --mount <folder with this file>:/opt/demo demo2477 \
        sh -c 'cd /opt/app && exec /opt/venv/bin/python /opt/demo/demo.py'

Locally, with the stand-in model (no GPU): S2S_BACKEND=fake python demo.py
(it then finds server.py in ../container).
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in (os.environ.get("S2S_APP_DIR", "/opt/app"), os.path.join(HERE, "..", "container")):
    if os.path.exists(os.path.join(d, "server.py")):
        sys.path.insert(0, os.path.abspath(d))
        break

import server  # noqa: E402  the submitted server, unchanged

FAKE_WORDS = "this is the stand in model speaking a few words of test text".split()


class TextMixin:
    """Remembers the text piece of the last model step, for the session to send."""
    piece = None

    def take_piece(self):
        p, self.piece = self.piece, None
        return p


class DemoHibiki(TextMixin, server.HibikiBackend):
    def load(self):
        super().load()
        import sentencepiece
        self.sp = sentencepiece.SentencePieceProcessor(model_file=self.tokenizer_path)
        self.vocab = self.sp.get_piece_size()
        # catch the text token of every model step; the call itself is unchanged
        lm_step = self.lm_gen.step
        backend = self

        def step(*args, **kwargs):
            tokens = lm_step(*args, **kwargs)
            backend.last_text = None if tokens is None else int(tokens[0, 0, 0])
            return tokens

        self.lm_gen.step = step

    def step(self, pcm, end_of_input):
        self.last_text = None
        out, spoke, finished = super().step(pcm, end_of_input)
        t = self.last_text
        self.piece = None
        if out is not None and t is not None and self.pad < t < self.vocab and t != self.eos:
            p = self.sp.id_to_piece(t)
            if not (p.startswith("<") and p.endswith(">")):          # no control or byte pieces
                self.piece = p.replace("▁", " ")
        return out, spoke, finished


def make_fake():
    from fake_backend import FakeBackend

    class DemoFake(TextMixin, FakeBackend):
        def step(self, pcm, end_of_input):
            out, spoke, finished = super().step(pcm, end_of_input)
            self.piece = None
            if out is not None and self.n % 6 == 0 and any(out):
                self.piece = " " + FAKE_WORDS[(self.n // 6) % len(FAKE_WORDS)]
            return out, spoke, finished

    return DemoFake()


def make_backend():
    return make_fake() if os.environ.get("S2S_BACKEND", "hibiki") == "fake" else DemoHibiki()


class TextStreamWS:
    """The session's WebSocket, passed through; after each English frame it also sends that
    step's text piece, if there is one."""

    def __init__(self, ws, backend):
        self.ws, self.backend = ws, backend
        self.sid, self.frames = "", 0

    def __aiter__(self):
        return self._messages()

    async def _messages(self):
        async for msg in self.ws:
            if msg.type == server.WSMsgType.TEXT and not self.sid:
                try:
                    m = json.loads(msg.data)
                    if isinstance(m, dict) and m.get("type") == "session_start":
                        self.sid = str(m.get("session_id", ""))
                except ValueError:
                    pass
            yield msg

    async def send_bytes(self, data, *args, **kwargs):
        await self.ws.send_bytes(data, *args, **kwargs)
        self.frames += 1
        piece = self.backend.take_piece()
        if piece:
            await self.ws.send_str(json.dumps({"type": "text", "session_id": self.sid,
                                               "frame": self.frames, "text": piece}))

    def __getattr__(self, name):
        return getattr(self.ws, name)


submitted_run_session = server.run_session


async def run_session(ws, app):
    app["backend"].take_piece()
    await submitted_run_session(TextStreamWS(ws, app["backend"]), app)


server.make_backend = make_backend
server.run_session = run_session

if __name__ == "__main__":
    print("demo server: the submitted server.py plus the text stream", flush=True)
    server.main()
