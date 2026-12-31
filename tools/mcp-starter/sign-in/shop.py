# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1", "pyjwt[crypto]"]
# ///
"""The shop's MCP server on http://127.0.0.1:8000/mcp. It only answers with a valid token."""

import asyncio

import jwt
from mcp.server import MCPServer
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.provider import AccessToken, TokenVerifier
from mcp.server.auth.settings import AuthSettings
from mcp.server.mcpserver.exceptions import ToolError

SIGN_IN = "http://127.0.0.1:9000"
SHOP = "http://127.0.0.1:8000/mcp"
ORDERS = {"A100": ("ana", "shipped"), "B200": ("ben", "packing")}


class CheckToken(TokenVerifier):
    keys = jwt.PyJWKClient(f"{SIGN_IN}/keys")

    async def verify_token(self, token):
        try:
            key = await asyncio.to_thread(self.keys.get_signing_key_from_jwt, token)
            # Signed by the sign-in server, meant for this shop, and not expired?
            claims = jwt.decode(
                token, key.key, algorithms=["RS256"], audience=SHOP, issuer=SIGN_IN,
                options={"require": ["exp", "aud", "iss", "sub"]},
            )
        except jwt.PyJWTError:
            return None
        return AccessToken(
            token=token, client_id=claims["client_id"], subject=claims["sub"],
            scopes=claims["scope"].split(), expires_at=claims["exp"], resource=SHOP,
        )


mcp = MCPServer(
    "maple-street-goods",
    token_verifier=CheckToken(),
    auth=AuthSettings(
        issuer_url=SIGN_IN,
        resource_server_url=SHOP,
        required_scopes=["orders:read"],
        validate_token_resource=True,
    ),
)


@mcp.tool()
def get_order_status(order_id: str) -> str:
    """Look up the status of one of your own orders, such as A100."""
    person = get_access_token().subject
    owner, status = ORDERS.get(order_id, (None, None))
    if owner != person:
        raise ToolError(f"You have no order {order_id}.")
    return status


if __name__ == "__main__":
    mcp.run(transport="streamable-http", port=8000)
