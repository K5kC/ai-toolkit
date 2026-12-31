# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "soundfile", "torch", "transformers>=5"]
# ///
"""Turn speech into text on your own computer, and see what noise does to it.

The first run downloads a small Whisper model (about 150 MB). After that, your
sound never leaves your machine. No API key.

    uv run listen.py                              # the samples in this folder
    uv run listen.py samples/two-sum.mp3 --noise 1
    uv run listen.py mine.wav --said "What I really said"
    uv run listen.py mine.wav --noise 2 --save noisy.wav
"""

import argparse
import re
from math import gcd
from pathlib import Path

import numpy as np
import soundfile
from scipy.signal import resample_poly
from transformers import WhisperForConditionalGeneration, WhisperProcessor
from transformers.utils import logging

logging.set_verbosity_error()
RATE = 16_000  # Whisper expects 16,000 values per second
SAMPLES = Path(__file__).parent / "samples"


def load(path):
    sound, rate = soundfile.read(path, always_2d=True)
    step = gcd(rate, RATE)
    return resample_poly(sound.mean(axis=1), RATE // step, rate // step)


def add_noise(sound, amount):
    """amount 1 = the noise is as loud as the voice."""
    loudness = np.sqrt((sound**2).mean())
    return sound + np.random.default_rng(0).normal(0, 1, len(sound)) * loudness * amount


def write_down(sound, tools, model, language):
    parts = []
    for start in range(0, len(sound), 30 * RATE):  # Whisper reads 30 seconds at a time
        piece = sound[start : start + 30 * RATE].astype(np.float32)
        picture = tools(piece, sampling_rate=RATE, return_tensors="pt").input_features
        ids = model.generate(picture, language=language, task="transcribe")
        parts.append(tools.batch_decode(ids, skip_special_tokens=True)[0].strip())
    return " ".join(parts)


def words(text):
    return re.sub(r"[^\w\s']", "", text.lower()).split()


def mistakes(said, heard):
    """Fewest words to change, add or drop to get from one text to the other."""
    row = list(range(len(heard) + 1))
    for i, a in enumerate(said, 1):
        old, row = row, [i]
        for j, b in enumerate(heard, 1):
            row.append(min(old[j] + 1, row[-1] + 1, old[j - 1] + (a != b)))
    return row[-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file", nargs="?", help="wav, mp3, flac or ogg (default: all samples)")
    parser.add_argument("--said", help="what was really said, to count the mistakes")
    parser.add_argument("--noise", type=float, default=0, help="1 = as loud as the voice")
    parser.add_argument("--model", default="tiny", help="tiny, base, small, medium or large-v3")
    parser.add_argument("--language", default="en")
    parser.add_argument("--save", help="save the noisy sound as a wav file")
    args = parser.parse_args()

    lines = (SAMPLES / "said.txt").read_text().splitlines()
    known = {name: said for name, said in (line.split(" | ") for line in lines)}
    if args.file:
        path = Path(args.file)
        inside = path.resolve().parent == SAMPLES.resolve()
        jobs = [(path, args.said or (known.get(path.name) if inside else None))]
    else:
        jobs = [(SAMPLES / name, said) for name, said in known.items()]

    name = f"openai/whisper-{args.model}"
    tools = WhisperProcessor.from_pretrained(name)
    model = WhisperForConditionalGeneration.from_pretrained(name)

    wrong = total = 0
    for path, said in jobs:
        sound = add_noise(load(path), args.noise)
        if args.save and args.file:
            soundfile.write(args.save, sound / max(1, np.abs(sound).max()), RATE)
        heard = write_down(sound, tools, model, args.language)
        print(path.name)
        if said:
            count = mistakes(words(said), words(heard))
            wrong, total = wrong + count, total + len(words(said))
            print(f"  said:  {said}")
            print(f"  heard: {heard}")
            print(f"  {count} of {len(words(said))} words wrong")
        else:
            print(f"  heard: {heard}")
    if len(jobs) > 1:
        print(f"\nAll samples: {wrong} of {total} words wrong ({wrong / total:.0%})")


if __name__ == "__main__":
    main()
