# Explain a Prediction

See why a model gave one answer, and what would change it.

## Works With

Any CSV file with a yes/no column. It trains its own model (gradient boosting) on your
file. No API key, and nothing leaves your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/explain-prediction

uv run explain.py sample.csv --target paid --row 1
uv run explain.py sample.csv --target paid --row 1 --set debt=550
uv run explain.py mine.csv --target bought --skip id
```

The sample has 1,500 made-up loans. Row 1 is a person who gets a no:

```text
Right on rows it hasn't seen: 85% (always the same answer: 57%)

What matters in general? Points lost when a column is mixed up
  debt              19.4
  income            15.3
  years_in_job       7.0
  job               -0.0
  shoe_size         -0.1

Why this answer for row 1? Chance of 'paid' = yes
  average row                    45%
  debt = 1150                   -29
  income = 2900                 -13
  years_in_job = 6               -2
  shoe_size = 44                 +1
  job = shop                     -0
  this row                        3%

With debt=550: 65%
```

- **In general:** mix up one column and count how many more answers are wrong.
- **Why this answer:** start with an average row and put in this person's values, one after
  the other, in many different orders. These averages are called Shapley values.
- **`--set`:** try other values.

Row 1 is never in the training data, whichever row you choose.

An explanation shows what this model uses. It doesn't prove that debt *causes* anything,
and it explains the model trained here, not one you already have. Don't decide about real
people's loans with it.

## Best For

- Finding out what a model really looks at
- Spotting a column that shouldn't matter but does
