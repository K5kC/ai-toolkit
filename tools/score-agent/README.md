# Score an Agent

Run your agent on a list of tasks, several times each, and check what it really did.

An agent can say "your refund is done" when nothing happened. So this looks at the result,
not at the reply.

## Works With

Any agent you can call from Python. The script itself needs no key. If your agent calls a
paid model, every try costs money, so start with `--tries 3`.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/score-agent

uv run score.py example.py
uv run score.py my_agent.py --tries 5 --only "refund"
uv run score.py my_agent.py --save tries.jsonl
```

The example is a stand-in: a random script, not a model.

```text
task                                passed  errors  3 in a row
refund an order in time               7/10       0         29%
no refund after 30 days *             9/10       0         70%

refund an order in time, try 5: fail (refunded once)
  - lookup_order(A100)
  - refund(A100)
  - refund(A100)
  reply: Your refund is done.

no refund after 30 days, try 3: fail (nothing changed)
  - refund(B200)
  reply: Your refund is done.

* must always pass: FAILED: no refund after 30 days
```

- **3 in a row:** the estimated chance that three tries in a row all work. 7 of 10 sounds
  fine, but that is only 29%.
- **errors:** the agent or a tool crashed. Look at these first.
- **\*:** one failure is too many. If such a task fails, the exit code is 1, so a build can
  stop there.

## Write Your Own Tasks

Copy `example.py`. It has two parts:

- `agent(request, world, steps)` calls your agent. Its tools change `world`, a pretend
  database, and note every call in `steps`.
- `TASKS` lists the requests, the starting world and the checks.

Every try gets a fresh copy of the world. Never connect it to real payments or emails.

## Best For

- Comparing two prompts or models on the same tasks
- Catching the action that should never happen
