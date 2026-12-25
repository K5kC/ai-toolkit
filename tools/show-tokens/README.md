# Show Tokens

See exactly where a tokenizer cuts your text.

Models read tokens, not letters. This prints the pieces, so you can see why
`strawberry` and ` strawberry` (with a space in front) are different to a model.

## Works With

| File | Provider | How it splits | Needs a key? |
|---|---|---|---|
| `openai.py` | ChatGPT / OpenAI | `tiktoken`, runs on your machine | No |

The splits are for OpenAI's `o200k_base` encoding only. Other models cut the
same text differently. To count tokens for Claude or Gemini, use
[count-tokens](../count-tokens/).

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependency on the fly.

```bash
cd tools/show-tokens

uv run openai.py
uv run openai.py "your own text" "another one"
```

Output:

```text
'Hello world' 2 ['Hello', ' world']
'unbelievability' 4 ['un', 'bel', 'iev', 'ability']
'strawberry' 3 ['st', 'raw', 'berry']
' strawberry' 1 [' strawberry']
```

A piece shown as `b'...'` is part of a character that was split across tokens,
which is common with emoji and some non-English scripts.

## Best For

- Seeing why models miscount letters in a word
- Comparing how English, code and other languages split
- Teaching what a token is
