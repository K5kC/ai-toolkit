# Chat History

See why a Claude chat gets more expensive every turn.

The API remembers nothing between calls. Your app re-sends the entire
conversation each time, so **input tokens grow every turn** while Claude's
replies stay about the same size. This script makes that visible.

## Works With

| File | Provider | What it shows | Needs a key? |
|---|---|---|---|
| `claude.py` | Claude | `input_tokens` / `output_tokens` / `stop_reason` per turn | Yes (small cost: 3 short calls) |

## Run

Uses [uv](https://docs.astral.sh/uv/) — the script declares its own
dependencies inline, so `uv run` installs them on the fly. No venv, no `pip`.

```bash
cd tools/chat-history

cp .env.example .env                # paste your key into .env
uv run claude.py
```

Expect three rows: `input_tokens` climbs each turn, `output_tokens` stays
roughly flat, and `stop_reason` is `end_turn`. Exact numbers vary by run.

## Using a Vocareum (or other gateway) key

Put the Vocareum key in `ANTHROPIC_API_KEY` and uncomment `ANTHROPIC_BASE_URL`
in `.env` (Vocareum: `https://claude.vocareum.com`, key starts with `voc-`). `claude.py` passes it to the
client; with it unset, the script calls Anthropic directly. Model names must be
ones your gateway allows — set `CLAUDE_MODEL` in `.env` to change it (e.g. `claude-opus-4-7`).

## Best For

- Understanding why long chats cost more and eventually hit the context window
- Seeing the one line that matters: `history.append(...)` after every reply
- A starting point for trimming or summarizing old turns in your own app
