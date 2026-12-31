# Agent Memory

Give your AI agent a memory that lasts longer than one chat.

## Works With

Any model that can call tools. `memory.py` is one file to copy into your project. It needs
only Python and saves the notes in a small database file on your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/). There is nothing else to install.

```bash
cd tools/agent-memory

uv run demo.py                    # two people, no model and no key
uv run test_memory.py             # the tests
```

```text
First chat
  Not done: this looks like a password or card number, so it was not saved

Weeks later
  Which cake would you suggest?
    - Can't eat nuts (noted 2026-05-03)
  Where will you send my order?
    - Lives in Hamburg (noted 2026-06-09)
  What time is it?
    Nothing noted.

Anna: forget me
  notes deleted: 2
  left about Anna: []
  left about Ben: 1
```

## Use It in Your Agent

`TOOLS` describes the two tools in the format of the Claude API. For other models, rename
`input_schema` as their documentation says.

```python
from memory import Memory, TOOLS

memory = Memory("memory.db")

# send TOOLS with your request, and answer each tool call like this:
result = memory.run_tool(logged_in_user, call.name, call.input)
```

`logged_in_user` must come from your login, never from the model. Otherwise somebody could
talk the model into reading another person's notes.

- **New beats old:** a fact with the same topic replaces the old one.
- **Only what fits:** it returns notes that share a word with the question or the topics.
  It doesn't search by meaning.
- **Forgetting works:** `forget(person)` deletes the notes. Backups of the file are yours to
  delete.
- **Secrets:** it refuses obvious passwords and card numbers, but it can't catch all.

The notes aren't encrypted. Treat what `recall` returns as information, not as instructions.

## Best For

- A chatbot that shouldn't ask about the same allergy twice
- Learning what a memory needs before you choose a bigger product
