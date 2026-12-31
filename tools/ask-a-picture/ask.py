# /// script
# requires-python = ">=3.10"
# dependencies = ["num2words", "pillow", "torch", "torchvision", "transformers>=5"]
# ///
"""Ask a small vision-language model about a picture, on your own computer.

The first run downloads SmolVLM 256M (about 500 MB). After that, your pictures
never leave your machine. No API key.

    uv run ask.py                                 # the sample receipt
    uv run ask.py photo.jpg "What is on the table?"
"""

import argparse
from pathlib import Path

import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor
from transformers.utils import logging

logging.set_verbosity_error()
NAME = "HuggingFaceTB/SmolVLM-256M-Instruct"
QUESTIONS = [
    "What is the total?",
    "Which item was the most expensive?",
    "What did this person drink?",
]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("picture", nargs="?", default=Path(__file__).parent / "receipt.png")
    parser.add_argument("question", nargs="*", default=QUESTIONS)
    args = parser.parse_args()

    device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    tools = AutoProcessor.from_pretrained(NAME)
    model = AutoModelForImageTextToText.from_pretrained(NAME, dtype=torch.float32).to(device)
    picture = Image.open(args.picture).convert("RGB")

    for question in args.question:
        print(question)
        for label, tiles in (("one look", False), ("in tiles", True)):
            tools.image_processor.do_image_splitting = tiles
            inputs = tools.apply_chat_template(
                [{"role": "user", "content": [
                    {"type": "image", "image": picture},
                    {"type": "text", "text": question},
                ]}],
                add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt",
            ).to(device)
            size = inputs["input_ids"].shape[1]
            out = model.generate(**inputs, max_new_tokens=60, do_sample=False)
            reply = tools.decode(out[0, size:], skip_special_tokens=True).strip()
            print(f"  {label}, {size:5} tokens: {reply}")


if __name__ == "__main__":
    main()
