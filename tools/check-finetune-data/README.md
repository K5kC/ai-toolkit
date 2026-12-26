# Check Fine-Tuning Data

Find the mistakes in your training file before you pay to train on it.

A model learns whatever is in the file, including empty answers and two replies
that disagree. This reads a JSONL file (one JSON object per line) and lists the
lines to look at.

## Works With

Any JSONL training file, whichever provider or library you use. Tell it your
field names with `--keys`, with the prompt first. No model and no API key, and
nothing leaves your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/check-finetune-data

uv run check.py sample.jsonl                                # a file with mistakes in it
uv run check.py your-data.jsonl --keys input,output
uv run check.py pairs.jsonl --keys prompt,chosen,rejected   # preference pairs, as for DPO
```

Output for `sample.jsonl`:

```text
line 3: same prompt as line 2, check they agree
line 4: empty: response
line 5: missing: response
line 5: unexpected: answer
line 6: not valid JSON (column 71)
6 lines, 4 with problems
```

It checks the shape of the data, not whether the answers are right. Read a
sample yourself too. It exits with 1 when it finds a problem, so you can use it
in a script.

For chat-style files with a single `messages` list, `--keys messages` checks
that each line has one, but does not look inside it.

## Best For

- A quick check before you upload a training file
- Spotting repeated prompts with different answers
- Checking preference pairs before DPO
