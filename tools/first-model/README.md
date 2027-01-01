# First Model

Train your first scikit-learn model: will this order come back?

## Works With

Python, scikit-learn and pandas. It makes up 2,000 shop orders. No download and no API key.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/first-model

uv run returns.py
```

```text
always the same answer   57.6%  (from 57.5% to 57.8%)
logistic regression      78.2%  (from 77.5% to 78.8%)
random forest            70.8%  (from 69.1% to 73.1%)

new orders, never seen:  70.5%
late clothes order:      92% chance of a return

40 different test sets:  76.0%  (from 70.5% to 78.5%)
```

- **First three lines:** each model is tested on five parts of the training orders.
- **New orders:** the final test. This split happens to be an unlucky one.
- **Last line:** the same recipe on 40 other splits shows how much luck is in one score.

## Best For

- Learning fit, predict and pipelines on a small example
- Seeing why one test score is not enough
- A starting point for your own table
