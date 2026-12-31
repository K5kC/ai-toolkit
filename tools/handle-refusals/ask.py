# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.25"]
# ///
"""Ask Claude, and handle a request that is declined. This costs money.

Needs `ant auth login` or ANTHROPIC_API_KEY.

    uv run ask.py "How do I prevent buffer overflows in C?"
"""

import sys

import anthropic

MODEL = "claude-opus-5-6"


def ask(client, question):
    reply = client.beta.messages.create(
        model=MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": question}],
        # If a safety check declines, try once more on another model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if reply.stop_reason == "refusal":  # HTTP 200, not an exception
        why = reply.stop_details
        # Partial text may exist. Don't use it.
        return {
            "answer": None,
            "category": why.category if why else None,
            "message": (why.explanation if why else None) or "This request was declined.",
        }
    text = "".join(block.text for block in reply.content if block.type == "text")
    return {"answer": text, "model": reply.model}


if __name__ == "__main__":
    print(ask(anthropic.Anthropic(), " ".join(sys.argv[1:]) or "How do I prevent buffer overflows in C?"))
