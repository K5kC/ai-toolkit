# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1", "pyjwt[crypto]"]
# ///
"""A practice sign-in server on http://127.0.0.1:9000. It has no passwords: never use it for real."""

import html
import json
import secrets
import time

import jwt
import uvicorn
from cryptography.hazmat.primitives.asymmetric import rsa
from mcp.client.oauth import issuer_hash
from mcp.server.auth.provider import (
    AuthorizationCode, OAuthAuthorizationServerProvider, construct_redirect_uri,
)
from mcp.server.auth.routes import create_auth_routes
from mcp.server.auth.settings import AuthSettings
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken
from starlette.applications import Starlette
from starlette.responses import HTMLResponse, JSONResponse, RedirectResponse
from starlette.routing import Route

ME = "http://127.0.0.1:9000"
SHOP = "http://127.0.0.1:8000/mcp"
KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PEOPLE = ["ana", "ben"]

# The one application this server knows. It was registered by hand.
AGENT = OAuthClientInformationFull(
    client_id="maple-agent",
    client_name="Maple Agent",
    redirect_uris=[f"http://127.0.0.1:3030/{issuer_hash(ME)}/callback"],
    grant_types=["authorization_code"],
    token_endpoint_auth_method="none",
    scope="orders:read",
)
waiting, codes = {}, {}


class SignIn(OAuthAuthorizationServerProvider):
    async def get_client(self, client_id):
        return AGENT if client_id == AGENT.client_id else None

    async def authorize(self, client, params):
        ticket = secrets.token_urlsafe(16)
        waiting[ticket] = params
        return f"{ME}/approve?ticket={ticket}"

    async def load_authorization_code(self, client, code):
        return codes.get(code)

    async def exchange_authorization_code(self, client, code):
        del codes[code.code]  # a code works once
        now = int(time.time())
        token = jwt.encode(
            {"iss": ME, "sub": code.subject, "aud": code.resource, "exp": now + 600,
             "iat": now, "client_id": client.client_id, "scope": " ".join(code.scopes)},
            KEY, algorithm="RS256", headers={"kid": "1"},
        )
        return OAuthToken(access_token=token, expires_in=600, scope=" ".join(code.scopes))

    async def load_refresh_token(self, client, refresh_token):
        return None


async def approve(request):
    if request.method == "GET":
        ticket = html.escape(request.query_params.get("ticket", ""))
        buttons = "".join(f'<button name="person" value="{p}">{p.title()}</button> ' for p in PEOPLE)
        return HTMLResponse(
            f"<h1>Maple Agent wants to read your orders</h1><form method=post>"
            f'<input type=hidden name=ticket value="{ticket}">Approve as: {buttons}</form>'
        )
    form = await request.form()
    params = waiting.pop(form.get("ticket"), None)
    if params is None or form.get("person") not in PEOPLE or params.resource != SHOP:
        return HTMLResponse("This request is not valid.", status_code=400)
    code = secrets.token_urlsafe(32)
    codes[code] = AuthorizationCode(
        code=code, client_id=AGENT.client_id, subject=form["person"],
        scopes=params.scopes or ["orders:read"], expires_at=time.time() + 60,
        code_challenge=params.code_challenge, redirect_uri=params.redirect_uri,
        redirect_uri_provided_explicitly=params.redirect_uri_provided_explicitly,
        resource=params.resource,
    )
    back = construct_redirect_uri(str(params.redirect_uri), code=code, state=params.state, iss=ME)
    return RedirectResponse(back, status_code=303)


async def keys(request):
    public = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(KEY.public_key()))
    return JSONResponse({"keys": [{**public, "kid": "1", "alg": "RS256", "use": "sig"}]})


# AuthSettings keeps the address exactly as written, without adding a "/".
issuer = AuthSettings(issuer_url=ME, resource_server_url=None).issuer_url

app = Starlette(routes=[
    *create_auth_routes(SignIn(), issuer),
    Route("/approve", approve, methods=["GET", "POST"]),
    Route("/keys", keys),
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9000, log_level="warning")
