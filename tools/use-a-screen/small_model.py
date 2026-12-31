# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow", "playwright", "torch", "torchvision", "transformers>=5"]
# ///
"""Let a small model fill in a form by looking at the screen. No API key.

You write the steps. The model only answers one question each time: where is it?
The first run downloads Qwen3.5-0.8B (about 1.8 GB). Needs Google Chrome.

    uv run small_model.py                 # asks you before it sends the form
    uv run small_model.py --show          # watch the browser
    uv run small_model.py --shrink 0.3    # give the model a smaller picture
"""

import argparse
import re

import torch
from transformers import AutoModelForImageTextToText, AutoProcessor
from transformers.utils import logging

from screen import Screen

logging.set_verbosity_error()
NAME = "Qwen/Qwen3.5-0.8B"
STEPS = [
    ("click", 'the "Order number" text box'),
    ("type", "A100"),
    ("click", 'the "It arrived damaged" option'),
    ("click", 'the "Note for the shop" text box'),
    ("type", "The kettle leaks."),
    ("click", 'the "Send return" button'),
]


class Pointer:
    def __init__(self):
        self.device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
        self.tools = AutoProcessor.from_pretrained(NAME)
        self.model = AutoModelForImageTextToText.from_pretrained(NAME, dtype=torch.float32).to(self.device)

    def find(self, picture, what):
        """Where is it? Returns a point in the picture, or None."""
        question = f'Locate {what} in this screenshot. Reply with JSON only: {{"point_2d": [x, y]}}'
        inputs = self.tools.apply_chat_template(
            [{"role": "user", "content": [
                {"type": "image", "image": picture}, {"type": "text", "text": question},
            ]}],
            add_generation_prompt=True, tokenize=True, return_dict=True, return_tensors="pt",
            enable_thinking=False,
        ).to(self.device)
        out = self.model.generate(**inputs, max_new_tokens=60, do_sample=False)
        reply = self.tools.decode(out[0, inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        found = re.search(r"\[\s*(\d+)\s*,\s*(\d+)\s*\]", reply)
        if not found:
            return None
        # This model counts from 0 to 1000 across the picture, whatever its size.
        return [int(n) / 1000 * side for n, side in zip(found.groups(), picture.size)]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--show", action="store_true", help="show the browser window")
    parser.add_argument("--shrink", type=float, default=1.0, help="size of the picture, 0.1 to 1")
    args = parser.parse_args()

    pointer = Pointer()
    screen = Screen(shrink=args.shrink, show=args.show)
    try:
        for action, value in STEPS:
            if action == "type":
                screen.run("type", {"text": value})
                print(f"typed   {value}")
                continue
            point = pointer.find(screen.run("screenshot", {}), value)  # look
            if point is None:
                print(f"stopped: the model gave no point for {value}")
                return
            screen.run("left_click", {"coordinate": point})  # act
            print(f"clicked {value} at {point[0]:.0f}, {point[1]:.0f}")
        # The page decides whether it worked, not the model.
        print("page says:", screen.page.inner_text("#done") or "nothing")
        screen.picture().save("result.png")
    except PermissionError as no:
        print("stopped:", no)
    finally:
        screen.close()


if __name__ == "__main__":
    main()
