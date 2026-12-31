# Sampling Playground

Turn the temperature and top-p dials and watch the next-word odds change.

A language model scores every possible next token, then picks one. These two
settings decide how adventurous that pick is.

## Works With

Any model: the idea is the same everywhere. The script uses five made-up scores
for the word after "The cat sat on the", so it needs no model and no API key.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependency on the fly.

```bash
cd tools/sampling-playground

uv run sample.py                                  # the original odds
uv run sample.py --temperature 0                  # always the top word
uv run sample.py --temperature 0.2                # safer
uv run sample.py --temperature 1.5 --top-p 0.9    # bolder, minus the long shots
```

Each line shows a word, its probability, and how often it came up in 1,000
draws. Add `--seed 1` to repeat the same draws.

`next_token_probs()` works on any array of scores, so you can copy it into your
own code.

## Best For

- Choosing a temperature for an app
- Seeing why temperature 0 always picks the same word here
- Teaching top-p without needing a model
