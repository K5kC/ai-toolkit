# Think First

Ask one model the same question three ways: at once, with steps, and thinking first.

## Works With

Qwen3 0.6B, a small open model (about 1.5 GB) that can switch its thinking on and off. No
API key, and nothing leaves your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/think-first

uv run think.py
uv run think.py "A box holds 24 eggs. 7 boxes arrive and 19 eggs break. How many are left?"
uv run think.py --show                    # print the thinking too
```

For the built-in question (7 trays of 14 rolls, 39 and 26 are sold, so 33 are left):

```text
--- At once (7 tokens)
14 rolls are left.

--- With steps (175 tokens)
...
**Final Answer:** The number of rolls left is $\boxed{33}$.

--- Thinking first (762 tokens)
...
```

More thinking isn't always better. On harder sums, this small model sometimes thinks until
it runs out of room and gives no answer at all. Try `--limit 300`.

## Best For

- Seeing why steps help with sums
- Deciding whether thinking is worth the extra tokens
