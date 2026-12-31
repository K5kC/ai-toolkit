# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Train a small network with and without skip connections, at any depth.

The task is to follow one wave. Runs locally: no API key and no framework.

    uv run train.py
    uv run train.py --depth 40 80 --runs 5
"""

import argparse

import numpy as np

X = np.linspace(-1, 1, 64)[:, None]
Y = np.sin(3 * X)
LEARNED = 0.01  # always answering 0 gives a loss of about 0.5


def start(depth, width, skip, rng):
    """Random starting weights: first layer, last layer, hidden weights, hidden biases."""
    W = [rng.normal(0, np.sqrt(2 / width), (width, width)) for _ in range(depth)]
    if skip:
        W = [w / depth for w in W]  # start each block near "do nothing"
    b = [np.zeros(width) for _ in range(depth)]
    first = rng.normal(0, 1, (1, width))
    last = rng.normal(0, 1 / np.sqrt(width), (width, 1))
    return [first, last, *W, *b]


def loss_and_gradients(params, skip):
    depth = (len(params) - 2) // 2
    first, last, W, b = params[0], params[1], params[2 : 2 + depth], params[2 + depth :]
    h = [X @ first]
    for w, c in zip(W, b):
        out = np.maximum(h[-1] @ w + c, 0)
        h.append(h[-1] + out if skip else out)  # the skip connection
    error = h[-1] @ last - Y

    g = 2 * error / len(X) @ last.T
    g_last = h[-1].T @ (2 * error / len(X))
    gW, gb = [None] * depth, [None] * depth
    for i in reversed(range(depth)):
        through = g * (h[i] @ W[i] + b[i] > 0)
        gW[i], gb[i] = h[i].T @ through, through.sum(axis=0)
        g = through @ W[i].T + (g if skip else 0)
    return np.mean(error**2), [X.T @ g, g_last, *gW, *gb]


def train(depth, skip, seed, width=16, steps=500, rate=0.01):
    """Return the training loss, the median of the last 100 steps, using the Adam update."""
    params = start(depth, width, skip, np.random.default_rng(seed))
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    losses = []
    for t in range(1, steps + 1):
        loss, grads = loss_and_gradients(params, skip)
        losses.append(loss)
        for p, grad, a, s in zip(params, grads, m, v):
            a += 0.1 * (grad - a)
            s += 0.001 * (grad**2 - s)
            p -= rate * (a / (1 - 0.9**t)) / (np.sqrt(s / (1 - 0.999**t)) + 1e-8)
    return np.median(losses[-100:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--depth", type=int, nargs="+", default=[5, 20, 60], help="hidden layers")
    parser.add_argument("--runs", type=int, default=10, help="repeat with this many random starts")
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--rate", type=float, default=0.01, help="learning rate")
    args = parser.parse_args()
    if min(*args.depth, args.runs, args.steps) < 1 or args.rate <= 0:
        parser.error("every value must be above 0")

    print(f"runs that learned the wave (loss below {LEARNED}), out of {args.runs}")
    print("layers  plain  with skips")
    for depth in args.depth:
        plain, skips = (
            sum(train(depth, s, seed, steps=args.steps, rate=args.rate) < LEARNED for seed in range(args.runs))
            for s in (False, True)
        )
        print(f"{depth:6d}  {plain:5d}  {skips:10d}", flush=True)
