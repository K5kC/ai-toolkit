# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Does a yes/no model treat groups of people alike? Count it for each group.

Reads a CSV file with one row per person: the group, what the model said and
what was really true. Nothing leaves your machine. No API key.

    uv run check.py sample.csv
    uv run check.py mine.csv --group age_group --model approved --truth paid_back
"""

import argparse
import csv
from collections import defaultdict

YES = {"1", "yes", "true", "y"}
NO = {"0", "no", "false", "n"}


def share(part, whole):
    return f"{part / whole:8.0%}" if whole else f"{'-':>8}"


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    parser.add_argument("--group", default="group", help="column with the group")
    parser.add_argument("--model", default="model", help="column with the model's yes or no")
    parser.add_argument("--truth", default="truth", help="column with the real yes or no")
    parser.add_argument("--small", type=int, default=30, help="warn below this many real yes cases")
    args = parser.parse_args()

    groups, skipped = defaultdict(list), 0
    with open(args.file, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for column in (args.group, args.model, args.truth):
            if column not in (reader.fieldnames or []):
                raise SystemExit(f"No column '{column}'. Found: {', '.join(reader.fieldnames or [])}")
        for row in reader:
            model, truth = ((row[c] or "").strip().lower() for c in (args.model, args.truth))
            if not {model, truth} <= YES | NO or not (row[args.group] or "").strip():
                skipped += 1  # no clear yes or no
                continue
            groups[row[args.group].strip()].append((model in YES, truth in YES))
    if not groups:
        raise SystemExit("No usable rows. Use yes/no, true/false or 1/0.")

    print(f"{'group':14}{'people':>8}{'said yes':>10}{'found':>8}{'correct':>9}")
    found, small = {}, []
    for name, rows in sorted(groups.items()):
        yes = sum(m for m, _ in rows)
        real = sum(t for _, t in rows)
        both = sum(m and t for m, t in rows)
        print(f"{name[:13]:14}{len(rows):8}{share(yes, len(rows)):>10}{share(both, real)}{share(both, yes):>9}")
        if real:
            found[name] = both / real
        if real < args.small:
            small.append(name)

    print("\nsaid yes: share of the group that got a yes")
    print("found:    of the people who are really a yes, the share that got one")
    print("correct:  of the people who got a yes, the share that was right")
    if len(found) > 1:
        low, high = min(found, key=found.get), max(found, key=found.get)
        gap = 100 * (found[high] - found[low])
        print(f"\nBiggest gap in 'found': {gap:.0f} points ({high} and {low})")
    if small:
        print(f"Too few real yes cases to be sure: {', '.join(small)}")
    if skipped:
        print(f"{skipped} rows skipped: no group, or no clear yes or no")


if __name__ == "__main__":
    main()
