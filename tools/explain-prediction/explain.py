# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scikit-learn"]
# ///
"""Why did the model say no? Train a model on a CSV file and explain one answer.

Nothing leaves your machine. No API key.

    uv run explain.py sample.csv --target paid --row 1
    uv run explain.py sample.csv --target paid --row 1 --set debt=550
"""

import argparse
import csv

import numpy as np
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.inspection import permutation_importance

YES, NO = {"1", "yes", "true", "y"}, {"0", "no", "false", "n"}


def read(path, target, skip):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows, names = list(reader), reader.fieldnames or []
    if target not in names:
        raise SystemExit(f"No column '{target}'. Found: {', '.join(names)}")
    for r in rows:
        if any(not (r[n] or "").strip() for n in names if n not in skip):
            raise SystemExit("Some fields are empty. Fill them or remove those rows first.")
        if r[target].strip().lower() not in YES | NO:
            raise SystemExit(f"'{target}' must be yes/no, true/false or 1/0")
    names = [n for n in names if n != target and n not in skip]
    return rows, names, np.array([r[target].strip().lower() in YES for r in rows])


def encoder(rows, name):
    """Numbers stay numbers. Words get a number each."""
    try:
        [float(r[name]) for r in rows]
        return float
    except ValueError:
        words = {w: i for i, w in enumerate(sorted({r[name].strip() for r in rows}))}

        def lookup(text):
            if text.strip() not in words:
                raise SystemExit(f"{name}: use one of {', '.join(words)}")
            return words[text.strip()]
        return lookup


def shares(chance, person, others, rng, orders=300):
    """Shapley values: give the others this person's values one by one, in many orders."""
    k, total = len(person), np.zeros(len(person))
    plans = [rng.permutation(k) for _ in range(orders // 2)]
    plans += [p[::-1] for p in plans]
    mixed = np.empty((orders, k + 1, k))
    for i, plan in enumerate(plans):
        mixed[i, :] = others[rng.integers(len(others))]
        for step, column in enumerate(plan):
            mixed[i, step + 1:, column] = person[column]
    p = chance(mixed.reshape(-1, k)).reshape(orders, k + 1)
    for i, plan in enumerate(plans):
        total[plan] += np.diff(p[i])
    return p[:, 0].mean(), total / orders


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("--target", required=True, help="the yes/no column to predict")
    parser.add_argument("--row", type=int, default=1, help="which person, 1 = first line of data")
    parser.add_argument("--set", nargs="*", default=[], metavar="COLUMN=VALUE", help="try other values")
    parser.add_argument("--skip", nargs="*", default=[], help="columns to leave out, such as ids")
    args = parser.parse_args()

    rows, names, y = read(args.file, args.target, args.skip)
    if not 1 <= args.row <= len(rows) or len(rows) < 50:
        raise SystemExit(f"Need 50 rows or more, and --row from 1 to {len(rows)}")
    code = {n: encoder(rows, n) for n in names}
    X = np.array([[code[n](r[n]) for n in names] for r in rows], dtype=float)

    # The person must not be in the training data.
    rng = np.random.default_rng(0)
    rest = rng.permutation(np.delete(np.arange(len(X)), args.row - 1))
    cut = len(rest) * 2 // 3
    train, test = rest[:cut], rest[cut:]
    if len(set(y[train])) < 2:
        raise SystemExit(f"'{args.target}' has only one answer in the training rows")
    model = GradientBoostingClassifier(random_state=0).fit(X[train], y[train])
    chance = lambda x: 100 * model.predict_proba(x)[:, 1]

    usual = max(y[test].mean(), 1 - y[test].mean())
    print(f"Right on rows it hasn't seen: {model.score(X[test], y[test]):.0%} "
          f"(always the same answer: {usual:.0%})")

    print("\nWhat matters in general? Points lost when a column is mixed up")
    drop = permutation_importance(model, X[test], y[test], n_repeats=10, random_state=0)
    for i in np.argsort(-drop.importances_mean):
        print(f"  {names[i]:16}{100 * drop.importances_mean[i]:6.1f}")

    person = X[args.row - 1]
    start, part = shares(chance, person, X[train], rng)
    print(f"\nWhy this answer for row {args.row}? Chance of '{args.target}' = yes")
    print(f"  {'average row':28}{start:5.0f}%")
    for i in np.argsort(-np.abs(part)):
        print(f"  {names[i] + ' = ' + rows[args.row - 1][names[i]].strip():28}{part[i]:+5.0f}")
    print(f"  {'this row':28}{chance(person[None])[0]:5.0f}%")

    if args.set:
        changed = person.copy()
        for item in args.set:
            name, _, value = item.partition("=")
            if name not in names:
                raise SystemExit(f"No column '{name}'. Found: {', '.join(names)}")
            try:
                changed[names.index(name)] = code[name](value)
            except ValueError:
                raise SystemExit(f"{name} needs a number") from None
        print(f"\nWith {', '.join(args.set)}: {chance(changed[None])[0]:.0f}%")


if __name__ == "__main__":
    main()
