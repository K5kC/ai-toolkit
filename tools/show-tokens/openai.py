# /// script
# requires-python = ">=3.9"
# dependencies = ["tiktoken"]
# ///
"""Show how an OpenAI tokenizer splits your text into tokens.

Runs locally with tiktoken: no API call, no key. The first run downloads the
o200k_base vocabulary (used by gpt-4o, gpt-4.1 and the o-series).

    uv run openai.py
    uv run openai.py "your own text" "another one"
"""

import sys

import tiktoken

EXAMPLES = ["Hello world", "unbelievability", "strawberry", " strawberry"]

encoding = tiktoken.get_encoding("o200k_base")

for text in sys.argv[1:] or EXAMPLES:
    ids = encoding.encode(text, disallowed_special=())
    # One character can span several tokens, so a piece may not be valid text
    # on its own. Those pieces are shown as raw bytes.
    pieces = []
    for token_id in ids:
        raw = encoding.decode_single_token_bytes(token_id)
        try:
            pieces.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            pieces.append(raw)
    print(repr(text), len(ids), pieces)
