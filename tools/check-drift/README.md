# Check Drift

See whether new data still looks like the data your model learned from.

## Works With

Two CSV files with the same columns. It doesn't need the model. No API key, and nothing
leaves your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/check-drift

uv run check.py training.csv month-10.csv
uv run check.py old.csv new.csv --skip id name --limit 0.2
```

The sample is a made-up delivery shop. In month 10, it delivers further away, and the
temperature sensor is broken:

```text
column            moved  chance  what changed
km                  53%     12%  average 2.261 -> 4.467  <- look
rain                 2%      6%
vehicle              2%      9%
temperature         90%     11%  always 0 now  <- look
parcels              5%      9%

Look at: km, temperature
```

- **moved:** the share of rows that now sit in a different range or group
- **chance:** how much would move by luck alone, in 99 of 100 cases

It reports a column when it moved by more than chance and by at least 10%. Then it ends
with exit code 1, so you can use it in a nightly job.

It can't see everything. If the same distance suddenly takes longer, the inputs look
normal and the model is still wrong. For that, compare its answers with what really
happened.

## Best For

- Checking new data before the model sees it
- Finding broken sensors, empty fields and changed units
