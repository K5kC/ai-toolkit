# /// script
# requires-python = ">=3.10"
# dependencies = ["claude-agent-sdk>=0.2.205"]
# ///
"""Example: test an agent's own code without a key: uv run test_agent.py"""
import asyncio
import tempfile
import unittest

from claude_agent_sdk import (
    ClaudeAgentOptions,
    ResultMessage,
    create_sdk_mcp_server,
    query,
    tool,
)

from fake_claude import FakeClaude

ORDERS = {"A100": "shipped"}  # an invented shop
looked_up = []


@tool("lookup_order", "Get the status of one order.", {"order_id": str})
async def lookup_order(args):
    looked_up.append(args["order_id"])
    status = ORDERS.get(args["order_id"])
    text = status or "No such order. Ask for the number again."
    return {"content": [{"type": "text", "text": text}], "is_error": not status}


async def ask(question, fake, folder):
    options = ClaudeAgentOptions(
        mcp_servers={"shop": create_sdk_mcp_server("shop", tools=[lookup_order])},
        tools=[],
        allowed_tools=["mcp__shop__lookup_order"],
        setting_sources=[],
        strict_mcp_config=True,
        max_turns=5,
        cwd=folder,
        env={**fake.env, "CLAUDE_CONFIG_DIR": folder},
    )
    async for message in query(prompt=question, options=options):
        if isinstance(message, ResultMessage):
            result = message
    return result


class AgentTest(unittest.TestCase):
    def test_unknown_order_goes_back_to_the_model(self):
        replies = [
            {"tool": "mcp__shop__lookup_order", "input": {"order_id": "Z999"}},
            "I could not find Z999.",
        ]
        # Claude Code may still be tidying up its folder when the test ends.
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
            with FakeClaude(replies) as fake:
                result = asyncio.run(ask("Where is Z999?", fake, folder))

        self.assertFalse(result.is_error)
        self.assertEqual(result.result, "I could not find Z999.")
        self.assertEqual(looked_up, ["Z999"])
        # The second request carries your tool's answer to the model.
        self.assertIn("No such order", str(fake.requests[-1]["messages"]))


if __name__ == "__main__":
    unittest.main()
