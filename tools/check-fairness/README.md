# Check Fairness

See whether a yes/no model treats groups of people alike.

A model can be right most of the time and still miss far more good people in one group
than in another. An average hides that, so this counts for each group.

## Works With

The results of any model, as a CSV file. No model and no API key, and nothing leaves
your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/check-fairness

uv run check.py sample.csv
uv run check.py mine.csv --group age_group --model approved --truth paid_back
```

One row per person: the group, what the model said and what was really true, as yes/no,
true/false or 1/0:

```text
group,model,truth
north,yes,yes
south,no,yes
```

Output for `sample.csv`, 600 made-up people who applied for a job:

```text
group           people  said yes   found  correct
north              365       41%     69%      80%
south              235       20%     39%      94%

Biggest gap in 'found': 30 points (north and south)
```

"Found" means: of the people who are really a yes, the share that got one. Here the model
finds 69% of the good people from the north and only 39% from the south.

A gap is a reason to look closer. It doesn't tell you the cause, and a small gap doesn't
prove that a model is fair. It also can't judge people whose real answer you never learn.

## Best For

- Checking a model for loans, hiring or support before launch, and again afterwards
- Finding groups with too few examples to be sure
