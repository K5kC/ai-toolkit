# Transfer Learning

Reuse a network that has learned some digits to recognise others, and see when that
helps and when it doesn't.

## Works With

Python, numpy and scikit-learn, whose built-in digit images it uses. No download, no
model and no API key.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/transfer-learning

uv run transfer.py                          # digits at random places
uv run transfer.py --centred                # digits in the middle
uv run transfer.py --examples 5 20 --new 0 1
```

Each test compares three models on images they have never seen:

| Column | Model |
|---|---|
| transfer | a frozen first layer from the other digits, plus a new last layer |
| from scratch | the same network, starting from random weights |
| pixels only | a simple model on the raw pixels |

With 50 examples per digit, one run gave:

| Digits | transfer | from scratch | pixels only |
|---|---|---|---|
| at random places | 77.8% | 68.7% | 53.6% |
| in the middle | 96.4% | 97.7% | 97.3% |

Transfer wins when the task is hard and loses when it is easy. Your numbers may
differ slightly.

## Best For

- Seeing what transfer learning adds when you have little data
- Remembering to compare with a simple model
- Trying it on other digits
