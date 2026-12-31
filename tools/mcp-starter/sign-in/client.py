# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1"]
# ///
"""Sign in to the shop in your browser, then ask about two orders."""

import asyncio

import httpx2
from mcp import Client
from mcp.client.oauth import BrowserAuth, RegisteredClient, ServerSettings

SHOP = "http://127.0.0.1:8000/mcp"
SIGN_IN = "http://127.0.0.1:9000"


async def show(response):
    request = response.request
    place = "shop   " if request.url.port == 8000 else "sign-in"
    print(f"{place} {request.method:4} {request.url.path} -> {response.status_code}")


def web():
    return httpx2.AsyncClient(event_hooks={"response": [show]})


auth = BrowserAuth(
    "Maple Agent",
    server_settings={SHOP: ServerSettings(
        issuer=SIGN_IN,
        client=RegisteredClient(issuer=SIGN_IN, client_id="maple-agent"),
        redirect_uri="http://127.0.0.1:3030/{issuer_hash}/callback",
    )},
    http_client_factory=web,
)


async def main():
    async with Client(SHOP, auth=auth) as client:
        for order_id in ("A100", "B200"):
            result = await client.call_tool("get_order_status", {"order_id": order_id})
            print(order_id, "|", result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
