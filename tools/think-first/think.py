# /// script
# requires-python = ">=3.10"
# dependencies = ["torch", "transformers>=5"]
# ///
"""Ask one model the same question three ways: at once, with steps, thinking first.

The first run downloads Qwen3 0.6B (about 1.5 GB). After that, nothing leaves
your machine. No API key.

    uv run think.py
    uv run think.py "A box holds 24 eggs. 7 boxes arrive and 19 eggs break. How many are left?"
    uv run think.py --show                        # print the thinking too
"""

import argparse

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.utils import logging

logging.set_verbosity_error()
NAME = "Qwen/Qwen3-0.6B"
QUESTION = (
    "A baker makes 7 trays with 14 rolls each. 39 rolls are sold in the "
    "morning and 26 at noon. How many are left?"
)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("question", nargs="?", default=QUESTION)
    parser.add_argument("--limit", type=int, default=2000, help="most tokens per answer")
    parser.add_argument("--show", action="store_true", help="print the thinking too")
    args = parser.parse_args()

    device = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
    words = AutoTokenizer.from_pretrained(NAME)
    dtype = torch.float32 if device == "cpu" else torch.float16
    model = AutoModelForCausalLM.from_pretrained(NAME, dtype=dtype).to(device)

    def ask(question, think=False, start="", limit=args.limit):
        text = words.apply_chat_template(
            [{"role": "user", "content": question}],
            tokenize=False, add_generation_prompt=True, enable_thinking=think) + start
        ids = words(text, return_tensors="pt").to(device)
        out = model.generate(**ids, max_new_tokens=limit, do_sample=False)[0]
        new = out[ids["input_ids"].shape[1]:]
        return words.decode(new, skip_special_tokens=True).strip(), len(new)

    def show(title, reply, tokens):
        print(f"--- {title} ({tokens} tokens)\n{reply}\n")

    print(args.question, "\n")
    short = args.question + " Answer with just the number, nothing else."
    show("At once", *ask(short, start="**Final answer:** ", limit=12))
    show("With steps", *ask(args.question))
    reply, tokens = ask(args.question, think=True)
    thinking, done, answer = reply.partition("</think>")
    if args.show:
        print(thinking.replace("<think>", "").strip(), "\n")
    show("Thinking first", answer.strip() if done else "(no answer: it was still thinking)", tokens)


if __name__ == "__main__":
    main()
