# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy", "scikit-learn"]
# ///
"""Compare transfer learning with training from scratch on small digit images.

A network learns some digits. Its first layer is then frozen and reused for
digits it has never seen. The images come with scikit-learn: no download and
no API key.

    uv run transfer.py
    uv run transfer.py --examples 5 20 --new 0 1
    uv run transfer.py --centred
"""

import argparse
import warnings

import numpy as np
from sklearn.datasets import load_digits
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier

warnings.filterwarnings("ignore")  # some runs stop before full convergence
IMAGES, LABELS = load_digits(return_X_y=True)
IMAGES = IMAGES.reshape(-1, 8, 8) / 16


def place(index, rng, centred):
    """Put each 8x8 digit on a 12x12 canvas: in the middle or somewhere random."""
    corners = np.full((len(index), 2), 2) if centred else rng.integers(0, 5, (len(index), 2))
    out = np.zeros((len(index), 12, 12))
    for canvas, i, (r, c) in zip(out, index, corners):
        canvas[r : r + 8, c : c + 8] = IMAGES[i]
    return out.reshape(len(index), -1)


def train_base(new, centred):
    """Train on every digit that is not in `new`."""
    rng = np.random.default_rng(0)
    source = rng.choice(np.where(~np.isin(LABELS, new))[0], 12_000)
    model = MLPClassifier((128,), max_iter=25, random_state=0)
    return model.fit(place(source, rng, centred), LABELS[source])


def features(base, x):
    """The output of the frozen first layer."""
    return np.maximum(x @ base.coefs_[0] + base.intercepts_[0], 0)


def trial(base, new, per_digit, seed, centred):
    rng = np.random.default_rng(seed)
    pools = [rng.permutation(np.where(LABELS == d)[0]) for d in new]
    train = np.concatenate([p[:per_digit] for p in pools])
    test = np.concatenate([p[-100:] for p in pools])  # never used for training
    x, x_test = place(train, rng, centred), place(test, rng, centred)
    y, y_test = LABELS[train], LABELS[test]
    head = LogisticRegression(max_iter=1000).fit(features(base, x), y)
    scratch = MLPClassifier((128,), max_iter=200, random_state=seed).fit(x, y)
    pixels = LogisticRegression(max_iter=1000).fit(x, y)
    return head.score(features(base, x_test), y_test), scratch.score(x_test, y_test), pixels.score(x_test, y_test)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--examples", type=int, nargs="+", default=[3, 10, 50], help="training images per new digit")
    parser.add_argument("--new", type=int, nargs="+", default=[7, 8, 9], help="digits the first network never sees")
    parser.add_argument("--centred", action="store_true", help="keep every digit in the middle")
    parser.add_argument("--runs", type=int, default=20)
    args = parser.parse_args()
    new = sorted(set(args.new))
    if not 2 <= len(new) <= 8 or not set(new) <= set(range(10)):
        parser.error("--new needs 2 to 8 different digits from 0 to 9")
    if min(args.examples) < 1 or max(args.examples) > 70:
        parser.error("--examples must be from 1 to 70, so that 100 images are left for testing")
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    base = train_base(new, args.centred)
    print(f"new digits: {', '.join(map(str, new))}   guessing gives {1 / len(new):.0%}")
    print("examples per digit   transfer   from scratch   pixels only")
    for n in args.examples:
        a, b, c = np.mean([trial(base, new, n, s, args.centred) for s in range(args.runs)], axis=0)
        print(f"{n:18d}   {a:8.1%}   {b:12.1%}   {c:11.1%}", flush=True)
