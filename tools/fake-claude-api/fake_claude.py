# /// script
# requires-python = ">=3.10"
# ///
"""A stand-in for the Claude Messages API that sends back replies you wrote.

In a test:       with FakeClaude(["Hello"]) as fake: ... fake.env ...
From a terminal: uv run fake_claude.py replies.json
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import count, groupby

KEY = "sk-ant-fake-key-for-tests"
# Blank these, or the agent could sign in or go somewhere else.
BLANK = (
    "ANTHROPIC_AUTH_TOKEN",
    "CLAUDE_CODE_OAUTH_TOKEN",
    "CLAUDE_CODE_USE_ANTHROPIC_AWS",
    "CLAUDE_CODE_USE_ANTHROPIC_GOOGLE_CLOUD",
    "CLAUDE_CODE_USE_BEDROCK",
    "CLAUDE_CODE_USE_FOUNDRY",
    "CLAUDE_CODE_USE_MANTLE",
    "CLAUDE_CODE_USE_VERTEX",
)


def check(replies):
    """Return every reply as a dict with wait, and either error or blocks."""
    if not isinstance(replies, list) or not replies:
        raise ValueError("replies must be a list with at least one reply")
    checked = []
    for number, reply in enumerate(replies, 1):
        parts = reply if isinstance(reply, list) else [reply]
        done = {"wait": 0, "blocks": []}
        for part in parts:
            if isinstance(part, str):
                part = {"text": part}
            keys = set(part) if isinstance(part, dict) else set()
            if keys == {"text"}:
                done["blocks"].append({"type": "text", "text": part["text"]})
            elif keys in ({"tool"}, {"tool", "input"}):
                done["blocks"].append({
                    "type": "tool_use",
                    "name": part["tool"],
                    "input": part.get("input", {}),
                })
            elif keys == {"wait"}:
                done["wait"] = part["wait"]
            elif keys == {"error"}:
                done["error"] = part["error"]
            else:
                raise ValueError(f"reply {number}: cannot read {part!r}")
        if bool(done["blocks"]) == ("error" in done):
            raise ValueError(f"reply {number}: give text or tools, or one error")
        checked.append(done)
    return checked


def turns_so_far(messages):
    """Count the model's turns. Two assistant messages in a row are one turn."""
    roles = [role for role, _ in groupby(m["role"] for m in messages)]
    return roles.count("assistant")


class FakeClaude:
    def __init__(self, replies, port=0):
        self.replies = check(replies)
        self.requests = []  # the body of every message request, oldest first
        self._ids = count(1)
        handler = type("Handler", (_Handler,), {"fake": self})
        self._server = ThreadingHTTPServer(("127.0.0.1", port), handler)
        self._server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self._server.server_port}"
        self.env = {
            "ANTHROPIC_BASE_URL": self.url,
            "ANTHROPIC_API_KEY": KEY,
            "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
            **{name: "" for name in BLANK},
        }

    def __enter__(self):
        threading.Thread(target=self._server.serve_forever, daemon=True).start()
        return self

    def __exit__(self, *_):
        self._server.shutdown()
        self._server.server_close()


class _Handler(BaseHTTPRequestHandler):
    fake = None

    def log_message(self, *_):
        pass

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        self.fail(404, "this stand-in only answers message requests")

    def do_POST(self):
        size = int(self.headers.get("content-length", 0))
        body = json.loads(self.rfile.read(size) or b"{}")
        path = self.path.split("?")[0]
        # Claude Code and Anthropic's Python client send the key in different headers.
        sent = {self.headers.get("x-api-key"), self.headers.get("authorization")}
        if not sent - {None} or sent - {None, KEY, f"Bearer {KEY}"}:
            return self.fail(401, "use the key from FakeClaude.env, not a real one")
        if path == "/v1/messages/count_tokens":
            return self.send_json(200, {"input_tokens": 100})
        if path != "/v1/messages":
            return self.fail(404, "this stand-in only answers message requests")

        self.fake.requests.append(body)
        turn = turns_so_far(body["messages"])
        if turn >= len(self.fake.replies):
            have = len(self.fake.replies)
            return self.fail(400, f"no reply {turn + 1}: you wrote only {have}")
        reply = self.fake.replies[turn]
        time.sleep(reply["wait"])
        if "error" in reply:
            return self.fail(reply["error"], "an error you asked for")
        self.send_message(body, reply["blocks"])

    def send_message(self, body, blocks):
        number = next(self.fake._ids)
        content = [dict(block) for block in blocks]
        for place, block in enumerate(content):
            if block["type"] == "tool_use":
                block["id"] = f"toolu_{number}_{place}"
        uses_tool = any(block["type"] == "tool_use" for block in content)
        stop = "tool_use" if uses_tool else "end_turn"
        message = {
            "id": f"msg_{number}",
            "type": "message",
            "role": "assistant",
            "model": body.get("model"),
            "content": content,
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {"input_tokens": 100, "output_tokens": 20},
        }
        if not body.get("stream"):
            return self.send_json(200, message)

        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.end_headers()
        start = {**message, "content": [], "stop_reason": None}
        self.event("message_start", message=start)
        for place, block in enumerate(content):
            if block["type"] == "text":
                empty = {**block, "text": ""}
                delta = {"type": "text_delta", "text": block["text"]}
            else:
                empty = {**block, "input": {}}
                part = json.dumps(block["input"])
                delta = {"type": "input_json_delta", "partial_json": part}
            self.event("content_block_start", index=place, content_block=empty)
            self.event("content_block_delta", index=place, delta=delta)
            self.event("content_block_stop", index=place)
        self.event(
            "message_delta",
            delta={"stop_reason": stop, "stop_sequence": None},
            usage={"output_tokens": 20},
        )
        self.event("message_stop")

    def event(self, kind, **data):
        line = json.dumps({"type": kind, **data})
        self.wfile.write(f"event: {kind}\ndata: {line}\n\n".encode())

    def fail(self, status, text):
        error = {"type": "api_error", "message": f"fake Claude: {text}"}
        self.send_json(status, {"type": "error", "error": error})

    def send_json(self, status, data):
        raw = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(raw)))
        if status >= 400:
            self.send_header("x-should-retry", "false")
        self.end_headers()
        self.wfile.write(raw)


def main():
    parser = argparse.ArgumentParser(description="Run a stand-in Claude API.")
    parser.add_argument("replies", help="JSON file with the list of replies")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    with open(args.replies, encoding="utf-8") as file:
        fake = FakeClaude(json.load(file), args.port)
    with fake:
        print("Paste this into the terminal that runs your agent:\n")
        for name, value in fake.env.items():
            print(f'export {name}="{value}"')
        print("\nPress Ctrl+C to stop.", flush=True)
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
