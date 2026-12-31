# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Does your new data still look like the data your model learned from?

Compares two CSV files column by column. Nothing leaves your machine. No API key.

    uv run check.py training.csv this-month.csv
    uv run check.py old.csv new.csv --skip id name --limit 0.2
"""

import argparse
import csv
import random
from bisect import bisect_right
from collections import Counter

EMPTY = "(empty)"


def number(text):
    try:
        value = float(text)
        return value if abs(value) < float("inf") else None  # also drops nan
    except ValueError:
        return None


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    if not rows:
        raise SystemExit(f"{path} has no rows")
    return {c: [(r[c] or "").strip() for r in rows] for c in reader.fieldnames}


def group(old, new):
    """Turn both columns into groups: ranges for numbers, values for words."""
    filled = [v for v in old if v]
    if filled and all(number(v) is not None for v in filled) and len(set(filled)) > 10:
        ordered = sorted(map(number, filled))
        cuts = sorted({ordered[len(ordered) * i // 10] for i in range(1, 10)})

        def place(v):
            if not v:
                return EMPTY
            return "(not a number)" if number(v) is None else bisect_right(cuts, number(v))
        return [place(v) for v in old], [place(v) for v in new], True
    common = {v for v, _ in Counter(filled).most_common(50)}
    name = lambda v: EMPTY if not v else v if v in common else "(other)"
    return [name(v) for v in old], [name(v) for v in new], False


def moved(a, b):
    """The share of rows that sit in a different group now. 0 = the same mix."""
    a, b = Counter(a), Counter(b)
    n, m = sum(a.values()), sum(b.values())
    return sum(abs(a[g] / n - b[g] / m) for g in a.keys() | b.keys()) / 2


def by_chance(a, b, rng, rounds=200):
    """How much would it move if both files came from the same place?"""
    both = a + b
    found = []
    for _ in range(rounds):
        rng.shuffle(both)
        found.append(moved(both[: len(a)], both[len(a):]))
    return sorted(found)[int(rounds * 0.99)]


def describe(old, new, is_number, a, b):
    empty_old, empty_new = (sum(not v for v in x) / len(x) for x in (old, new))
    if abs(empty_new - empty_old) >= 0.05:
        return f"empty {empty_old:.0%} -> {empty_new:.0%}"
    if is_number:
        x, y = ([number(v) for v in c if number(v) is not None] for c in (old, new))
        if not y:
            return "no numbers any more"
        if len(set(y)) == 1:
            return f"always {y[0]:g} now"
        return f"average {sum(x) / len(x):.4g} -> {sum(y) / len(y):.4g}"
    a, b = Counter(a), Counter(b)
    top = max(sorted(a.keys() | b.keys()), key=lambda g: abs(a[g] / len(old) - b[g] / len(new)))
    return f"{top}: {a[top] / len(old):.0%} -> {b[top] / len(new):.0%}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("old", help="CSV file the model learned from")
    parser.add_argument("new", help="CSV file with new data")
    parser.add_argument("--skip", nargs="*", default=[], help="columns to leave out, such as ids")
    parser.add_argument("--limit", type=float, default=0.1, help="report from this share on")
    args = parser.parse_args()

    old, new, rng = read(args.old), read(args.new), random.Random(0)
    print(f"{'column':16}{'moved':>7}{'chance':>8}  what changed")
    look = []
    for column in old:
        if column in args.skip or column not in new:
            continue
        a, b, is_number = group(old[column], new[column])
        share, chance = moved(a, b), by_chance(a, b, rng)
        alarm = share > chance and share >= args.limit
        text = describe(old[column], new[column], is_number, a, b) if share > chance else ""
        print(f"{column[:15]:16}{share:7.0%}{chance:8.0%}  {text}{'  <- look' if alarm else ''}".rstrip())
        if alarm:
            look.append(column)

    gone, extra = [c for c in old if c not in new], [c for c in new if c not in old]
    if gone:
        print("Missing in the new file:", ", ".join(gone))
    if extra:
        print("Only in the new file:", ", ".join(extra))
    print("\nLook at:", ", ".join(look + gone) if look or gone else "nothing stands out")
    raise SystemExit(1 if look or gone else 0)


if __name__ == "__main__":
    main()
