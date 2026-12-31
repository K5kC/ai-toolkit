# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Watch gradient descent fit a line, and see what the learning rate does.

Fits fare = w * distance + b to three taxi rides. The right answer is w=2, b=1.
Runs locally: no API key. Edit X and Y to try your own data.

    uv run fit_line.py
    uv run fit_line.py --rate 0.01
    uv run fit_line.py --rate 0.2 --steps 20
"""

import argparse

import numpy as np

X = np.array([1.0, 2.0, 3.0])  # distance in km
Y = np.array([3.0, 5.0, 7.0])  # fare


def gradient_descent(x, y, rate, steps):
    """Yield (step, w, b, loss), starting from w=0 and b=0."""
    w, b = 0.0, 0.0
    for step in range(steps + 1):
        error = w * x + b - y
        yield step, w, b, np.mean(error**2)
        w -= rate * 2 * np.mean(error * x)
        b -= rate * 2 * np.mean(error)


def largest_stable_rate(x):
    """Above this rate, the steps overshoot by more each time."""
    a = np.column_stack([x, np.ones(len(x))])
    return 2 / np.linalg.eigvalsh(2 * a.T @ a / len(x)).max()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--rate", type=float, default=0.1, help="learning rate")
    parser.add_argument("--steps", type=int, default=100)
    args = parser.parse_args()
    if args.rate <= 0:
        parser.error("--rate must be above 0")
    if args.steps < 1:
        parser.error("--steps must be at least 1")

    print(f"rate={args.rate}  (this data diverges above {largest_stable_rate(X):.3f})")
    every = max(1, args.steps // 10)
    first = None
    for step, w, b, loss in gradient_descent(X, Y, args.rate, args.steps):
        first = loss if first is None else first
        if step % every == 0 or step == args.steps:
            print(f"step {step:>5}  w={w:<10.4g} b={b:<10.4g} loss={loss:.4g}")
        if not np.isfinite(loss) or loss > 1e6 * first:
            print(f"stopped at step {step}: the loss blew up, so try a smaller rate")
            break
