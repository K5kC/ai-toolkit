# Fake Claude API

Test an agent without a key, a bill or a model. You write the replies, and a small
server on your computer sends them back as if it were Claude.

Use it to check the code around the model: your tools, permissions, hooks and error
handling. The answers are yours, so it says nothing about what Claude would reply.

## Works With

- The Claude Agent SDK and Claude Code (`claude -p`)
- Anthropic's Python client, for messages and streaming

The server needs Python 3.10 or later and nothing else. The commands below use
[uv](https://docs.astral.sh/uv/).

## Run

```bash
cd tools/fake-claude-api
uv run test_agent.py
```

It runs a real agent with one tool. The model's part is scripted: ask for an order
that does not exist, then give up politely. The test checks that the tool's error
got back to the model.

## Use It in Your Tests

Copy [fake_claude.py](fake_claude.py) next to your tests.

```python
with FakeClaude(["Hello"]) as fake:
    options = ClaudeAgentOptions(setting_sources=[], env=fake.env)
    # run your agent, then look at what it sent:
    print(fake.requests[-1]["messages"])
```

Also give each test its own `CLAUDE_CONFIG_DIR` and `cwd`, as
[test_agent.py](test_agent.py) does, so your own settings stay out of it. If
`fake.requests` is empty, the agent did not use this server. Stop and find out why.

## Write the Replies

One item for each turn the model takes.

| Reply | What it does |
|---|---|
| `"Hello"` | says this |
| `{"tool": "Read", "input": {"file_path": "a.txt"}}` | asks for a tool |
| `["Let me look.", {"tool": ...}, {"tool": ...}]` | several things in one turn |
| `{"error": 529}` | fails with this HTTP status |
| `[{"wait": 30}, "Sorry, slow"]` | waits first, to test your time limit |

If the agent asks for more turns than you wrote, it gets an error that says so.

## Use It From a Terminal

For TypeScript, or `claude -p`:

```bash
uv run fake_claude.py replies.example.json
```

It prints the settings to paste into a second terminal. Close that terminal when you
finish, or later runs there will still point at the stand-in.

## Before You Start

- **Tools really run.** If a reply asks for `Bash` with a delete command and your
  settings allow it, the files are gone. Test in an empty folder.
- **Settings can win over it.** A settings file, or your company's managed settings, can
  send Claude Code to another address.
- **Subagents start from the first reply**, because each has its own conversation.
- **Do not count requests exactly.** Claude Code may repeat one that failed.
- Token counts are made up, so any cost you see is too.

Checked with Agent SDK 0.2.205 for Python on Linux. The TypeScript SDK was not tried.

To check the server itself: `uv run test_fake_claude.py`.

## Best For

- Tests that run on every change, with no key in the build
- Seeing what your agent does when Claude is slow or returns an error
- Learning how the agent loop works, one turn at a time
