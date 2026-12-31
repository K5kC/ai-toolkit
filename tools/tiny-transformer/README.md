# Tiny Transformer

Train a complete little transformer that spells words backwards, look inside it, and then
take a part away.

## Works With

Python and PyTorch. No model to download and no API key. Training takes less than a
minute on a laptop.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/tiny-transformer

uv run train.py
uv run train.py lemon garden --look       # which letters does it look at?
uv run train.py --without places          # or attention, or thinking
```

With `--look`, you see how it reads the word from the end:

```text
writes   looks at (percent)
            g    a    r    d    e    n
   n        0    0    0    1    1   98
   e        0    0    3    4   92    1
   d        0    0    0   99    0    1
   r        1    0   89    0   10    0
   a        0  100    0    0    0    0
   g       92    6    1    0    0    0
```

Words of six letters without a mistake:

| Model | Right |
|---|---|
| everything | 100% |
| `--without places` (it isn't told the order) | 36% |
| `--without attention` | 0% |
| `--without thinking` (no feed-forward network) | 100% |

This task needs only looking, so the feed-forward network isn't missed. Language needs it.
Your numbers may differ slightly.

## Best For

- Reading a whole transformer in one short file
- Finding out what each part is for by removing it
