# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Which way of cutting a document lets a search find whole answers?

Cuts your document in several ways, searches each version with your questions and
counts how often the whole answer comes back. No model and no API key.

    uv run compare.py handbook.md questions.jsonl
    uv run compare.py handbook.md questions.jsonl --words 40 80 160 --top 1
    uv run compare.py handbook.md --show sentences --words 40
"""

import argparse
import json
import math
import re
from collections import Counter


def fixed(text, size):
    """Every `size` words, repeating the last fifth."""
    words, step = text.split(), max(1, size - size // 5)
    return [" ".join(words[i:i + size]) for i in range(0, max(1, len(words) - size // 5), step)]


def fill(parts, size):
    """Put whole parts together until a chunk is full."""
    chunks, now = [], []
    for part in parts:
        if now and len(" ".join(now + [part]).split()) > size:
            chunks.append(" ".join(now))
            now = []
        now.append(part)
    return chunks + [" ".join(now)] if now else chunks


def split_sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", " ".join(text.split())) if s]


def sentences(text, size):
    return fill(split_sentences(text), size)


def headings(text, size):
    """Cut at Markdown headings, and repeat the heading in every chunk below it."""
    chunks = []
    for section in re.split(r"(?m)^(?=#{1,6} )", text):
        title, body = "", section
        if section.startswith("#"):
            title, _, body = section.partition("\n")
            title = title.lstrip("# ").strip()
        room = max(1, size - len(title.split()))
        chunks += [f"{title}: {c}" if title else c for c in fill(split_sentences(body), room)]
    return chunks


WAYS = {"fixed": fixed, "sentences": sentences, "headings": headings}


def words(text):
    return re.findall(r"\w+", text.lower())


def search(chunks, question):
    """BM25, the usual keyword search. Returns the chunks, best first."""
    bags = [Counter(words(c)) for c in chunks]
    average = sum(sum(b.values()) for b in bags) / len(bags)
    seen = Counter(w for b in bags for w in b)

    def points(bag):
        size = 0.25 + 0.75 * sum(bag.values()) / average
        return sum(math.log(1 + (len(bags) - seen[w] + 0.5) / (seen[w] + 0.5))
                   * bag[w] * 2.5 / (bag[w] + 1.5 * size) for w in set(words(question)))
    return [c for _, c in sorted(((points(b), c) for b, c in zip(bags, chunks)), key=lambda x: -x[0])]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("document", help="a text or Markdown file")
    parser.add_argument("questions", nargs="?", help='one {"question": ..., "answer": ...} per line')
    parser.add_argument("--words", type=int, nargs="+", default=[25, 50, 100], help="chunk sizes")
    parser.add_argument("--top", type=int, default=2, help="how many chunks the search returns")
    parser.add_argument("--show", choices=WAYS, help="print the chunks and stop")
    args = parser.parse_args()
    if min(args.words) < 5 or args.top < 1:
        parser.error("use 5 words or more, and --top 1 or more")

    with open(args.document, encoding="utf-8") as f:
        text = f.read()
    if not text.strip():
        parser.error("the document is empty")
    if args.show:
        for i, chunk in enumerate(WAYS[args.show](text, args.words[0]), 1):
            print(f"[{i}] {chunk}\n")
        return
    if not args.questions:
        parser.error("add a file with questions, or use --show")

    flat = lambda t: " ".join(words(t))
    with open(args.questions, encoding="utf-8") as f:
        tests = [json.loads(line) for line in f if line.strip()]
    for t in tests:
        if flat(t["answer"]) not in flat(text):
            raise SystemExit(f"This answer is not in the document word for word: {t['answer']}")
    if not tests:
        raise SystemExit("No questions found")

    print(f"{'way':11}{'words':>6}{'chunks':>8}{'whole':>8}{'found':>8}{'read':>7}")
    missed = Counter()
    for size in args.words:
        for name, cut in WAYS.items():
            chunks = cut(text, size)
            whole = found = read = 0
            for t in tests:
                answer = f" {flat(t['answer'])} "
                has = lambda c: answer in f" {flat(c)} "
                best = search(chunks, t["question"])[:args.top]
                ok = any(map(has, best))
                whole += any(map(has, chunks))
                found += ok
                read += sum(len(c.split()) for c in best)
                missed[t["question"]] += not ok
            n = len(tests)
            print(f"{name:11}{size:6}{len(chunks):8}{whole:5}/{n}{found:6}/{n}{read / n:7.0f}")
    print("\nwhole: the answer sits in one chunk, not cut in two")
    print(f"found: that chunk is among the first {args.top} results")
    print("read:  words the model has to read for each question")
    if any(missed.values()):
        question, times = missed.most_common(1)[0]
        print(f"\nMissed most often ({times} of {len(args.words) * len(WAYS)}): {question}")


if __name__ == "__main__":
    main()
