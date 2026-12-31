# /// script
# requires-python = ">=3.10"
# dependencies = ["anthropic>=2.25"]
# ///
"""Test ask.py against a small server on this computer. No key, no bill.

    uv run test_ask.py
"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import anthropic

from ask import ask

USAGE = {"input_tokens": 10, "output_tokens": 5}
BASE = {"id": "msg_1", "type": "message", "role": "assistant", "stop_sequence": None, "usage": USAGE}
TEXT = [{"type": "text", "text": "Check the length first."}]


def refusal(category, explanation, content=()):
    details = {"type": "refusal", "category": category, "explanation": explanation}
    return BASE | {"model": "claude-opus-5-6", "content": list(content), "stop_reason": "refusal", "stop_details": details}


REPLIES = [
    BASE | {"model": "claude-opus-5-6", "content": TEXT, "stop_reason": "end_turn"},
    BASE | {"model": "claude-opus-5-5", "content": TEXT, "stop_reason": "end_turn"},  # another model answered
    refusal("cyber", "This request was declined because it could enable cyber harm."),
    refusal(None, None, TEXT),  # stopped partway, no reason given
]
seen = []


class Server(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        seen.append((self.headers["anthropic-beta"], body))
        data = json.dumps(REPLIES[len(seen) - 1]).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


server = HTTPServer(("127.0.0.1", 0), Server)
threading.Thread(target=server.serve_forever, daemon=True).start()
client = anthropic.Anthropic(api_key="not-a-key", base_url=f"http://127.0.0.1:{server.server_port}")
results = [ask(client, "How do I prevent buffer overflows in C?") for _ in REPLIES]
server.shutdown()

for result in results:
    print(result)
assert results[0]["answer"] and results[0]["model"] == "claude-opus-5-6"
assert results[1]["model"] == "claude-opus-5-5"
assert results[2]["answer"] is None and results[2]["category"] == "cyber"
assert results[3] == {"answer": None, "category": None, "message": "This request was declined."}
assert "server-side-fallback-2026-07-01" in seen[0][0] and seen[0][1]["fallbacks"] == "default"
print("all tests passed")
