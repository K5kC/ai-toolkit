"""Compare two models without knowing which answer is whose.

Put the answers in a file like answers.example.json. No API key, no packages.

    python blind_test.py answers.example.json
"""

import argparse
import json
import random
from math import comb


def luck(wins, losses):
    """How often would two equally good models differ at least this much? (sign test)"""
    n, best = wins + losses, max(wins, losses)
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, k) for k in range(best, n + 1)) / 2**n)


def judge(rows, models, choose):
    """Show each pair in a random order and count the choices."""
    wins = {name: 0 for name in models}
    ties = 0
    for row in rows:
        order = random.sample(models, 2)
        pick = choose(row["question"], row[order[0]], row[order[1]])
        if pick in ("1", "2"):
            wins[order[int(pick) - 1]] += 1
        else:
            ties += 1
    return wins, ties


def ask(question, first, second):
    print(f"\n{'=' * 40}\n{question}\n\n[1] {first}\n\n[2] {second}\n")
    while (pick := input("Which is better? 1, 2 or t for a tie: ").strip()) not in ("1", "2", "t"):
        pass
    return pick


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file")
    rows = json.load(open(parser.parse_args().file, encoding="utf-8"))
    models = [key for key in rows[0] if key != "question"]
    if len(models) != 2:
        raise SystemExit("Each row needs a question and exactly two answers.")
    random.shuffle(rows)
    wins, ties = judge(rows, models, ask)
    print(f"\n{'=' * 40}")
    for name in models:
        print(f"{name}: {wins[name]}")
    print(f"ties: {ties}")
    chance = luck(*wins.values())
    print(f"Two equally good models would differ this much {chance:.0%} of the time.")
    print("That is hard to explain by luck." if chance < 0.05 else "This could easily be luck. Add more questions.")


if __name__ == "__main__":
    main()
