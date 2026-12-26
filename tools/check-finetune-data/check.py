# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check a fine-tuning file (JSONL) for common mistakes before you train.

Reads one JSON object per line and reports broken lines, wrong keys, empty
fields and repeated prompts. Runs locally: nothing is uploaded.

    uv run check.py sample.jsonl
    uv run check.py pairs.jsonl --keys prompt,chosen,rejected
"""

import argparse
import json
import sys


def is_empty(value):
    return value is None or (isinstance(value, (str, list, dict)) and not value) or (
        isinstance(value, str) and not value.strip()
    )


def check(lines, keys):
    """Yield (line number, problem). The first key is treated as the prompt."""
    seen = {}
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            yield number, "blank line"
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError as error:
            yield number, f"not valid JSON (column {error.colno})"
            continue
        if not isinstance(row, dict):
            yield number, "expected a JSON object"
            continue

        missing = [key for key in keys if key not in row]
        extra = [key for key in row if key not in keys]
        if missing:
            yield number, f"missing: {', '.join(missing)}"
        if extra:
            yield number, f"unexpected: {', '.join(extra)}"
        for key in keys:
            if key in row and is_empty(row[key]):
                yield number, f"empty: {key}"
        if "chosen" in keys and "rejected" in keys and not missing:
            if row["chosen"] == row["rejected"]:
                yield number, "chosen and rejected are the same"

        if keys[0] in row and not is_empty(row[keys[0]]):
            prompt = json.dumps(row[keys[0]], sort_keys=True)
            if prompt in seen:
                yield number, f"same {keys[0]} as line {seen[prompt]}, check they agree"
            else:
                seen[prompt] = number


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file")
    parser.add_argument(
        "--keys",
        default="prompt,response",
        help="keys every line must have, prompt first (default: prompt,response)",
    )
    args = parser.parse_args()
    keys = [key.strip() for key in args.keys.split(",") if key.strip()]
    if not keys:
        parser.error("--keys needs at least one name")

    try:
        with open(args.file, encoding="utf-8-sig") as file:
            lines = file.read().split("\n")
    except (OSError, UnicodeDecodeError) as error:
        parser.error(f"cannot read {args.file}: {error}")
    if lines and not lines[-1].strip():  # the newline at the end of the file
        lines.pop()
    if not lines:
        sys.exit("the file is empty")

    problems = list(check(lines, keys))
    for number, problem in problems:
        print(f"line {number}: {problem}")
    print(f"{len(lines)} lines, {len({n for n, _ in problems})} with problems")
    sys.exit(1 if problems else 0)
