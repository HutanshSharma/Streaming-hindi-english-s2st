# Demo window

A small desktop window (Python, Tkinter) for the Hindi → English streaming speech model. It sends Hindi
audio to the server in 80 ms frames, plays the English as it arrives, and draws both on one time axis, so
the lag can be seen.

## Replay: no server, no GPU

```
python -m pip install aiohttp numpy sounddevice
python live_demo.py --replay sessions
```

Pick a session and press Enter. `sessions/` holds real sessions recorded on 10 and 11 December 2026, when the model
was running on one H100 GPU. A replay generates nothing. It uses what was saved then:

- the Hindi, at the real-time pace it was sent;
- the English audio, at its place on the recorded playback timeline, pauses included;
- each piece of English text, at the time it arrived. The dates session is from before the server sent text, so
  it shows a Whisper transcript of the recorded English instead, and the window says so.

One session is 30 s of crowd noise with no one speaking to it, a test clip from the competition's judges: the model stays silent apart from one stray phrase.
These sessions are selected examples. The scores on all 415 test clips are in the report. H plays the Hindi
alone, Esc stops, F11 is full screen.

## Live, with a running server

```
python live_demo.py --url ws://HOST:8000/ws --out "Headphones"
```

Start the server from `../container` first (the weights are needed). The server's token, if it has one, is
read from `S2S_TEST_TOKEN` or asked for. Enter translates the selected clip, Space starts and stops the
microphone, O opens any audio file (converted with ffmpeg). Play the English on earphones: if the microphone
hears it, the model gets its own English back as input.

The plain server sends audio only. To see the English text as well, run `demo.py` in place of `server.py`: it
imports the same server and also sends the model's text. Audio, weights and settings are the same.

To try the protocol without a model, with a stand-in that plays a tone:

```
S2S_BACKEND=fake S2S_HOST=127.0.0.1 S2S_PORT=8000 python demo.py
python live_demo.py --no-token
```

## Video

`python render_video.py plan.json demo.mp4` renders the sessions listed in `plan.json` (Windows, ffmpeg). It
steps the same window one video frame at a time, at the recorded timing. Only the loudness of the Hindi is
changed: it is lowered while the English speaks.

## Files

| File | What |
|---|---|
| `live_demo.py` | the window, the audio and the connection to the server |
| `replay.py` | replay of saved sessions |
| `demo.py` | the server plus the model's text stream |
| `render_video.py`, `plan.json` | the video |
| `clips/` | Hindi clips with their transcript and reference English |
| `sessions/` | recorded sessions: Hindi sent, English received, both on the playback timeline (Hindi left, English right), text with arrival times, `info.json` |

## Credits

The Hindi speech in `clips/` and `sessions/` is from
[IndicVoices](https://huggingface.co/datasets/ai4bharat/IndicVoices) by AI4Bharat, CC BY 4.0, joined and
converted to 24 kHz mono. The crowd-noise recording was given to us by the competition's judges. The logos belong to their owners.
