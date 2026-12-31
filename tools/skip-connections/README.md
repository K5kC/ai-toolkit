# Skip Connections

Train a deep network with and without skip connections, and watch the plain one
stop learning.

A skip connection adds a layer's input to its output. It is the idea behind
ResNet, and transformers use it too.

## Works With

Plain Python and numpy. No model, no API key and no framework: the backward pass
is written out, so you can read it.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependency on the fly.

```bash
cd tools/skip-connections

uv run train.py                             # takes about half a minute
uv run train.py --depth 40 80 --runs 5
uv run test_train.py                        # checks the gradients
```

The first command prints something like this:

```text
runs that learned the wave (loss below 0.01), out of 10
layers  plain  with skips
     5     10          10
    20     10          10
    60      1          10
```

The deep plain network is a gamble, and tiny rounding differences can decide a run.
So its count may differ by a few on your computer. The pattern should not.

## What It Does Not Show

- It is a toy with 16 neurons per layer, not an image network.
- The version with skips also starts with smaller weights. Without that, adding many
  outputs together would blow up.
- There is no batch normalisation, which the real ResNet uses.

## Best For

- Seeing why very deep networks need skip connections
- Teaching backpropagation through a skip
- Trying other depths and learning rates
