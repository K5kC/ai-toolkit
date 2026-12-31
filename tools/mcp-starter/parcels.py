# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1"]
# ///
"""A second tiny MCP server: the parcel desk of the invented shop. agent.py starts it."""

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import ToolAnnotations

mcp = MCPServer("parcel-desk", version="1.0.0")

WAITING = {"B200"}


@mcp.tool(annotations=ToolAnnotations(read_only_hint=False))
def hold_parcel(order_id: str) -> str:
    """Stop the parcel of one order from being sent, such as B200."""
    if order_id not in WAITING:
        raise ToolError(f"The parcel of {order_id} has already left.")
    return f"The parcel of {order_id} is on hold."


if __name__ == "__main__":
    mcp.run()
