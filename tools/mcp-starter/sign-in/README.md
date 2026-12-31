# MCP Sign-In

A remote MCP server that wants to know who you are, a practice sign-in server, and a client that opens your browser.

## Run

Uses [uv](https://docs.astral.sh/uv/). Ports 8000, 9000 and 3030 must be free.
Open three terminals in this folder, and start them in this order:

```bash
uv run sign_in_server.py   # 1. the sign-in server
uv run shop.py             # 2. the MCP server
uv run client.py           # 3. opens your browser: approve as Ana or Ben
```

Output if you approve as Ana:

```text
shop    GET  /.well-known/oauth-protected-resource/mcp -> 200
sign-in GET  /.well-known/oauth-authorization-server -> 200
sign-in POST /token -> 200
A100 | shipped
B200 | Error executing tool get_order_status: You have no order B200.
```

Run the client again and approve as Ben: now B200 works and A100 doesn't.

## Make It Yours

- **Replace `sign_in_server.py`.** It is for practice: it has no passwords, and forgets
  everything when it stops. Use a real sign-in service.
- **Keep `CheckToken` in `shop.py`.** Change the two addresses. It checks who signed the
  token, that it is meant for this server, and that it hasn't expired.
- **Check the person in every tool.** A valid token says who is asking, not what they may see.
- **Use https** for everything that isn't on your own computer.

Tested with version 2.4.1 of the official Python SDK, protocol version 2026-07-28.
