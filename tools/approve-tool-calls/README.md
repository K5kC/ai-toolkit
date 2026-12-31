# Approve Tool Calls

Let your AI agent do the harmless things alone, and make it wait for you before the risky ones.

An instruction such as "ask before you send money" is only text, and a model
can ignore it. This puts the pause in code, around the tool itself.

## Works With

Any model or framework. You pass in the tool name and arguments the model asked
for. There is no API key, and everything stays in one SQLite file on your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/approve-tool-calls

uv run demo.py   # an invented shop with hand-written calls
```

Output:

```text
look up:      {'id': 1, 'status': 'done', 'result': {'order': 'A100', 'status': 'delivered'}}
small refund: {'id': 2, 'status': 'done', 'result': 'paid back 5 for A100'}
wrong type:   {'status': 'refused', 'error': 'amount must be a number'}
unknown tool: {'status': 'refused', 'error': "unknown tool; available: ['order_status', 'refund']"}
big refund:   {'id': 3, 'status': 'waiting'}
still waits:  {'id': 3, 'status': 'waiting'}
approved:     {'id': 3, 'status': 'done', 'result': 'paid back 80 for A100'}
run again:    {'id': 3, 'status': 'done', 'result': 'paid back 80 for A100'}
```

## Use It in Your Agent

Copy `gate.py` next to your code:

```python
from gate import Gate

gate = Gate("gate.db", wait_seconds=3600)

@gate.tool(rule="run")          # harmless: runs at once
def order_status(order: str): ...

@gate.tool()                    # the default: a person must approve
def refund(order: str, amount: float): ...

answer = gate.request(name, args)   # one tool call from the model
answer = gate.resume(answer["id"])  # later: runs it if it was approved
```

A rule can also be a function of the arguments that returns `"run"`, `"ask"` or
`"deny"`, for example to let small refunds through.

Answer from another terminal:

```bash
uv run gate.py gate.db waiting
uv run gate.py gate.db approve 3 --by noor
uv run gate.py gate.db reject 3 --by noor --reason "wrong order"
uv run gate.py gate.db log
```

## What It Does

- Runs the saved call, so the arguments cannot change after approval
- Runs an approved call once, even if two processes try
- Treats no answer as no: a call expires after `wait_seconds`
- Refuses unknown tools, missing or extra arguments, and wrong `str`, `int`, `float` or `bool` types
- Logs requests, refusals, decisions and results

## What It Does Not Do

- **Check who approved.** `--by` is only a label. Anyone who can write to the
  file can approve, so keep it where the agent and its tools cannot reach it.
- **Check that the action still makes sense.** The order may have been refunded
  while you were deciding. Check that inside the tool.
- **Retry.** If a tool fails or the program stops halfway, the call stays
  `failed` or `running`. Look at what happened before you ask again.
- **Support `async` tools.** Wrap yours in a normal function.

Arguments and results are saved as plain text, so keep passwords out of them.

## Best For

- Agents that send messages, move money or delete things
- Trying out approval before you build a screen for it
- Keeping a record of what an agent asked for and who allowed it
