# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Score the search step of a RAG system: recall, precision and MRR.

Reads one question per line (JSONL) with the passages that should be found
and the passages your search returned, best first. Runs locally.

    uv run score.py sample.jsonl
    uv run score.py results.jsonl -k 5
"""

import argparse
import json
import sys


def score(relevant, retrieved, k):
    """Return (recall, precision, reciprocal rank) for the top k results."""
    wanted, seen, hits = set(relevant), set(), []
    for passage in retrieved[:k]:
        hits.append(passage in wanted and passage not in seen)  # count a repeat once
        seen.add(passage)
    reciprocal = next((1 / rank for rank, hit in enumerate(hits, start=1) if hit), 0.0)
    return sum(hits) / len(wanted), sum(hits) / k, reciprocal


def read(path):
    rows = []
    with open(path, encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"line {number}: not valid JSON (column {error.colno})")
            if not isinstance(row, dict) or not isinstance(row.get("question"), str):
                raise ValueError(f"line {number}: needs a question")
            for key in ("relevant", "retrieved"):
                ids = row.get(key)
                if not isinstance(ids, list) or not all(isinstance(i, (str, int)) for i in ids):
                    raise ValueError(f"line {number}: {key} must be a list of passage ids")
            rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file")
    parser.add_argument("-k", type=int, default=3, help="how many results to look at (default: 3)")
    args = parser.parse_args()
    if args.k < 1:
        parser.error("-k must be at least 1")
    try:
        rows = read(args.file)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    answerable = [row for row in rows if row["relevant"]]
    if not answerable:
        sys.exit("no question has a relevant passage, so there is nothing to score")

    print("recall  precision  rr    question")
    results = []
    for row in answerable:
        result = score(row["relevant"], row["retrieved"], args.k)
        results.append(result)
        missing = [str(i) for i in row["relevant"] if i not in row["retrieved"][: args.k]]
        note = f"  (missing: {', '.join(missing)})" if missing else ""
        print(f"{result[0]:<7.2f} {result[1]:<10.2f} {result[2]:<5.2f} {row['question']}{note}")

    recall, precision, mrr = (sum(column) / len(results) for column in zip(*results))
    print(f"\nrecall@{args.k} {recall:.2f}  precision@{args.k} {precision:.2f}  MRR@{args.k} {mrr:.2f}")
    skipped = len(rows) - len(answerable)
    print(f"{len(answerable)} questions scored, {skipped} skipped (no relevant passage)")
