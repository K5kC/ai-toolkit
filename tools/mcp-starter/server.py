# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1"]
# ///
"""A tiny MCP server for Maple Street Goods, an invented shop.

client.py starts it for you:

    uv run client.py
"""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

mcp = MCPServer("maple-street-goods", version="1.0.0")

ORDERS = {"A100": "shipped", "B200": "packing"}


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Look up the status of one order, such as A100. It cannot change the order."""
    if order_id not in ORDERS:
        raise ToolError(f"No order {order_id}. An order ID looks like A100.")
    return ORDERS[order_id]


@mcp.resource("shop://returns-policy")
def returns_policy() -> str:
    """The shop's rule for returns."""
    return "Unused items can be returned within 30 days."


@mcp.prompt()
def late_order(order_id: str) -> str:
    """Draft a reply about a late order."""
    return f"Check order {order_id}, then write a short, honest reply about the delay."


if __name__ == "__main__":
    mcp.run()  # stdio is the default transport
