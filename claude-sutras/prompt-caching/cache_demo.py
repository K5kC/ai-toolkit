# /// script
# requires-python = ">=3.9"
# dependencies = ["anthropic", "python-dotenv"]
# ///
"""Ask two questions about one long document and watch the cache counters.

A sample rental_agreement.txt sits next to this script (any long text file works).
Run:

    cp .env.example .env        # then paste in your key
    uv run cache_demo.py
"""

import os

from dotenv import load_dotenv
import anthropic

load_dotenv()  # loads .env from this folder or a parent

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit(
        "ANTHROPIC_API_KEY is not set.\n"
        "  1. cp .env.example .env\n"
        "  2. put your key in .env (console.anthropic.com -> API keys)\n"
        "  3. run this from the claude-sutras/prompt-caching folder so .env is found"
    )

# Optional: set ANTHROPIC_BASE_URL to route through a gateway such as Vocareum.
# Leave it unset to call Anthropic directly with your own key.
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")  # gateways may allow only some models

client = anthropic.Anthropic(base_url=os.getenv("ANTHROPIC_BASE_URL") or None)

agreement = open("rental_agreement.txt").read()  # sample is about 3.5K tokens


def ask(question):
    reply = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system="Answer questions about this rental agreement.",
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": agreement,
                    "cache_control": {"type": "ephemeral"},
                },
                {"type": "text", "text": question},
            ],
        }],
    )
    u = reply.usage
    print(f"write={u.cache_creation_input_tokens} read={u.cache_read_input_tokens} new={u.input_tokens}")


ask("How much notice is needed before moving out?")
ask("Who pays for repairs?")
