# /// script
# requires-python = ">=3.9"
# dependencies = ["anthropic", "python-dotenv"]
# ///
"""Watch a Claude chat grow: every call re-sends the whole conversation.

The Messages API is stateless, so the app keeps the history and sends it all
on every turn. Run this and watch input_tokens climb while output_tokens
stay about the same.

    cp .env.example .env        # then paste in your key
    uv run claude.py
"""

import os

from dotenv import load_dotenv
import anthropic

load_dotenv()  # loads .env from this folder or a parent

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit(
        "ANTHROPIC_API_KEY is not set.\n"
        "  1. cp .env.example .env\n"
        "  2. put a real key in .env (get one at console.anthropic.com -> API keys)\n"
        "  3. run this from the tools/chat-history folder so .env is found"
    )

# Optional: set ANTHROPIC_BASE_URL to route through a gateway such as Vocareum.
# Leave it unset to call Anthropic directly.
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")  # gateways may allow only some models

client = anthropic.Anthropic(base_url=os.getenv("ANTHROPIC_BASE_URL") or None)
history = []

print("turn  input_tokens  output_tokens  stop_reason")

for turn, question in enumerate(
    [
        "Give me a pasta recipe.",
        "Make it vegan.",
        "Now double it.",
    ],
    start=1,
):
    history.append({"role": "user", "content": question})

    reply = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        system="You are a concise cooking assistant.",
        messages=history,  # the whole conversation, every time
    )

    history.append({"role": "assistant", "content": reply.content})
    print(
        f"{turn:<6}{reply.usage.input_tokens:<14}"
        f"{reply.usage.output_tokens:<15}{reply.stop_reason}"
    )
