# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1"]
# ///
"""Start server.py over stdio and call it. No model is involved.

    uv run client.py
"""

import asyncio
from pathlib import Path

from mcp import Client, StdioServerParameters

SERVER = StdioServerParameters(
    command="uv",
    args=["run", "--quiet", str(Path(__file__).with_name("server.py"))],
)


async def main():
    async with Client(SERVER) as client:
        print("protocol:", client.protocol_version)

        tools = await client.list_tools()
        print("tools:", [tool.name for tool in tools.tools])
        print("input:", tools.tools[0].input_schema["properties"])

        for order_id in ("A100", "Z999"):
            result = await client.call_tool("get_order_status", {"order_id": order_id})
            print(order_id, "error:", result.is_error, "|", result.content[0].text)

        page = await client.read_resource("shop://returns-policy")
        print("resource:", page.contents[0].text)

        prompt = await client.get_prompt("late_order", {"order_id": "A100"})
        print("prompt:", prompt.messages[0].content.text)


asyncio.run(main())
