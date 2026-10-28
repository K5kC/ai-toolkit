# /// script
# requires-python = ">=3.9"
# dependencies = ["anthropic", "python-dotenv"]
# ///
"""Send a receipt photo to Claude and see what it costs in input tokens.

An image is just another content block in the message. Put a photo next to this
script as receipt.jpg, then:

    cp .env.example .env        # then paste in your key
    uv run receipt_demo.py
"""

import base64
import os

from dotenv import load_dotenv
import anthropic

load_dotenv()  # loads .env from this folder or a parent

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit(
        "ANTHROPIC_API_KEY is not set.\n"
        "  1. cp .env.example .env\n"
        "  2. put your key in .env (console.anthropic.com -> API keys)\n"
        "  3. run this from the claude-sutras/multimodality folder so .env is found"
    )

# Optional: set ANTHROPIC_BASE_URL to route through a gateway such as Vocareum.
# Leave it unset to call Anthropic directly with your own key.
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")  # gateways may allow only some models

client = anthropic.Anthropic(base_url=os.getenv("ANTHROPIC_BASE_URL") or None)

with open("receipt.jpg", "rb") as f:
    photo = base64.standard_b64encode(f.read()).decode("utf-8")

reply = client.messages.create(
    model=MODEL,
    max_tokens=1000,
    messages=[{
        "role": "user",
        "content": [
            {
                "type": "image",
                "source": {"type": "base64", "media_type": "image/jpeg", "data": photo},
            },
            {"type": "text", "text": "List each item with its price, then the total before tip."},
        ],
    }],
)

print(reply.content[0].text)
print("input_tokens =", reply.usage.input_tokens)
