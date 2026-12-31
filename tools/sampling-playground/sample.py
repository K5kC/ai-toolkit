# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""See what temperature and top-p do to a model's next-token choice.

Uses five made-up scores for the word after "The cat sat on the", so it needs
no model and no key. Edit TOKENS and LOGITS to try your own.

    uv run sample.py
    uv run sample.py --temperature 0.2
    uv run sample.py --temperature 1.5 --top-p 0.9
"""

import argparse

import numpy as np

TOKENS = ["mat", "sofa", "floor", "roof", "moon"]
LOGITS = np.array([3.0, 2.2, 1.5, 0.4, -0.5])


def next_token_probs(logits, temperature=1.0, top_p=1.0):
    """Return the probability of each token after temperature and top-p."""
    if temperature == 0:  # greedy: always the highest score
        probs = np.zeros(len(logits))
        probs[np.argmax(logits)] = 1.0
        return probs

    scaled = logits / temperature
    probs = np.exp(scaled - scaled.max())
    probs /= probs.sum()

    order = np.argsort(probs)[::-1]
    before = np.cumsum(probs[order]) - probs[order]
    dropped = order[before >= top_p]  # the top token always stays
    probs[dropped] = 0
    return probs / probs.sum()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--temperature", type=float, default=1.0)
    parser.add_argument("--top-p", type=float, default=1.0)
    parser.add_argument("--draws", type=int, default=1000)
    parser.add_argument("--seed", type=int, help="repeat the same draws")
    args = parser.parse_args()
    if args.temperature < 0:
        parser.error("--temperature must be 0 or more")
    if not 0 < args.top_p <= 1:
        parser.error("--top-p must be above 0 and at most 1")
    if args.draws < 1:
        parser.error("--draws must be at least 1")

    probs = next_token_probs(LOGITS, args.temperature, args.top_p)
    rng = np.random.default_rng(args.seed)
    counts = rng.multinomial(args.draws, probs)

    print(f"temperature={args.temperature} top_p={args.top_p} draws={args.draws}")
    for token, prob, count in zip(TOKENS, probs, counts):
        print(f"{token:<6} {prob:6.1%} {count:>6}  {'#' * round(prob * 40)}")
