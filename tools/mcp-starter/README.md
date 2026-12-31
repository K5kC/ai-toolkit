# MCP Starter

A small MCP server you can copy and fill with your own tools, plus a client to try it without any AI model.

MCP (Model Context Protocol) is a shared way for an AI app to use tools and data
that live in another program.

## Works With

Any app that can start a local (stdio) MCP server. There is no API key. Tested
with version 2.4.1 of the official Python SDK, protocol version 2026-07-28.

## Run

Uses [uv](https://docs.astral.sh/uv/), which fetches the rest.

```bash
cd tools/mcp-starter

uv run client.py   # starts server.py for you and calls it
```

Output:

```text
protocol: 2026-07-28
tools: ['get_order_status']
input: {'order_id': {'type': 'string'}}
A100 error: False | shipped
Z999 error: True | Error executing tool get_order_status: No order Z999. An order ID looks like A100.
resource: Unused items can be returned within 30 days.
prompt: Check order A100, then write a short, honest reply about the delay.
```

The SDK also prints one log line about the unknown order `Z999`. That is expected.

## Let a Model Use It

`agent.py` connects a small model on your own computer to two servers: `server.py`
and `parcels.py`. The first run downloads Qwen3 0.6B (about 1.5 GB). No API key.

```bash
uv run agent.py "Has order B200 been sent yet?"
uv run agent.py "Please stop the parcel of order B200."   # asks you first
```

```text
tools: get_order_status, hold_parcel
model wants: get_order_status {'order_id': 'B200'}
  result: packing
answer: The order B200 has not yet been sent.
```

A model this small sometimes answers without looking. Tools that change something
only run after you type `y`.

## Add a Sign-In

[sign-in/](sign-in/) has the same shop as a remote server that wants to know who you are.

## Make It Yours

1. Replace `get_order_status` in `server.py` with your own function. The text in
   triple quotes is what the model reads, so say what the tool does and does not do.
2. Raise `ToolError` with a helpful message when the model can fix its mistake.
3. Never `print` in the server. Its output carries the MCP messages.
4. In your AI app's MCP settings, use the command `uv` with the arguments `run`
   and the full path to `server.py`.

`server.py` has no sign-in and no check of who is asking. Add both before you put
real data behind it or share it over a network.

## Best For

- Learning what an MCP server is by changing one
- Starting a server for your own files, database or API
- Checking a tool before you connect it to a model
