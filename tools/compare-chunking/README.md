# Compare Chunking

Cut your document in several ways, and see which one lets a search find whole answers.

## Works With

Any text or Markdown file. It uses a keyword search (BM25), so there is no model to
download and no API key. Nothing leaves your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/compare-chunking

uv run compare.py handbook.md questions.jsonl
uv run compare.py handbook.md questions.jsonl --words 40 80 160 --top 1
uv run compare.py handbook.md --show headings --words 25      # look at the chunks
```

Write one question per line, with the answer copied word for word from the document:

```json
{"question": "How long does a repair take?", "answer": "A repair usually takes ten working days."}
```

Output for the made-up handbook:

```text
way         words  chunks   whole   found   read
fixed          25      11    7/8     5/8     49
sentences      25      12    8/8     7/8     38
headings       25      13    8/8     8/8     36
fixed          50       6    7/8     7/8     96
sentences      50       5    8/8     8/8     88
headings       50       7    8/8     8/8     68
fixed         100       3    8/8     8/8    180
sentences     100       3    8/8     8/8    162
headings      100       6    8/8     8/8     79

whole: the answer sits in one chunk, not cut in two
found: that chunk is among the first 2 results
read:  words the model has to read for each question

Missed most often (2 of 9): Can I get my money back for a sale item?
```

| Way | How it cuts |
|---|---|
| fixed | every so many words, repeating the last fifth |
| sentences | whole sentences until the chunk is full |
| headings | at Markdown headings, and repeats the heading in each chunk |

Here, cutting at headings finds all answers and gives the model the least to read. Your
document may behave differently, and a search by meaning can rank the chunks in another
order.

## Best For

- Choosing a chunk size with your own questions
- Seeing which answers get cut in two
