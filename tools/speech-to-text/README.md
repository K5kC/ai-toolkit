# Speech to Text

Turn speech into text on your own computer, then add noise and see what the model makes
of it.

## Works With

Whisper, a free speech model from OpenAI, in any size. The smallest one is about 150 MB
and runs on a normal laptop. No API key, and your sound never leaves your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/speech-to-text

uv run listen.py                                    # all samples
uv run listen.py samples/two-sum.mp3 --noise 1      # noise as loud as the voice
uv run listen.py mine.wav --said "What I really said"
uv run listen.py mine.wav --noise 2 --save noisy.wav
uv run listen.py mine.mp3 --model base --language de
```

It reads wav, mp3, flac and ogg. Convert a phone recording (m4a) first:

```bash
ffmpeg -i recording.m4a recording.wav
```

Two of the samples:

```text
two-sum.mp3
  said:  Now let's solve Two Sum
  heard: now let's solve. to some.
  2 of 5 words wrong
crystal-clear.wav
  said:  Let's look at an example to make this crystal clear
  heard: let's look at an example to make this crystal clear.
  0 of 10 words wrong
```

Mistakes in all five samples together, out of 64 words:

| Noise, compared with the voice | tiny | base |
|---|---|---|
| none | 4 | 5 |
| half as loud | 19 | 14 |
| as loud | 27 | 25 |
| twice as loud | 54 | 36 |

Your numbers may differ slightly.

## Best For

- Trying speech recognition with your own voice and accent
- Seeing that a model writes *something* even when it can't hear you
- Comparing model sizes before you pick one

## Samples

`crystal-clear-noisy.wav` is noisy on purpose: it is what the model hears with `--noise 2`.
The other clips in `samples/` come from the [@k5kc_](https://www.youtube.com/@k5kc_) channel.
They are here to try this tool. Please don't use them to copy the voice.
