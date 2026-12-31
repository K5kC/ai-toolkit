# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Put a person in front of the risky tools of an AI agent.

Import Gate in your agent, or answer waiting requests from a terminal:

    uv run gate.py gate.db waiting
    uv run gate.py gate.db approve 1 --by noor
    uv run gate.py gate.db reject 1 --by noor --reason "wrong order"
    uv run gate.py gate.db log
"""

import argparse
import inspect
import json
import os
import sqlite3
import sys
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS calls (
    id INTEGER PRIMARY KEY, tool TEXT, args TEXT, status TEXT,
    expires REAL, by TEXT, reason TEXT, result TEXT);
CREATE TABLE IF NOT EXISTS log (at REAL, call INTEGER, event TEXT, detail TEXT);
"""


NAMES = {str: "text", int: "a whole number", float: "a number", bool: "true or false"}


class Gate:
    def __init__(self, path, wait_seconds=3600):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)
        self.wait_seconds = wait_seconds
        self.tools = {}

    def tool(self, rule="ask"):
        """Register a function. rule is "run", "ask", "deny", or a function of
        the arguments that returns one of them. Unsure? The default asks."""

        def register(function):
            if inspect.iscoroutinefunction(function):
                raise TypeError("async tools are not supported; wrap yours in a normal function")
            self.tools[function.__name__] = (function, rule)
            return function

        return register

    def request(self, name, args):
        """Handle one tool call from the model. Returns a dict to send back to it."""
        problem = self._problem(name, args)
        if problem:
            self._log(None, "refused", f"{name}: {problem}")
            return {"status": "refused", "error": problem}
        rule = self.tools[name][1]
        if callable(rule):
            try:
                rule = rule(**args)
            except Exception as error:  # a broken rule must not let a call through
                rule = f"error: {error}"
        if rule not in ("run", "ask"):
            self._log(None, "refused", f"{name} {json.dumps(args)}: rule said {rule}")
            return {"status": "refused", "error": "this call is not allowed"}
        status = "approved" if rule == "run" else "waiting"
        call = self.db.execute(
            "INSERT INTO calls (tool, args, status, expires, by) VALUES (?, ?, ?, ?, ?)",
            (name, json.dumps(args), status, time.time() + self.wait_seconds, "rule" if rule == "run" else None),
        ).lastrowid
        self._log(call, status, f"{name} {json.dumps(args)}")
        return self.resume(call)

    def resume(self, call):
        """Run a call if it was approved. Runs the saved call, and only once."""
        if self._row(call)["tool"] not in self.tools:
            raise KeyError(f"call {call} needs the tool {self._row(call)['tool']}, which is not registered")
        claimed = self.db.execute(
            "UPDATE calls SET status = 'running' WHERE id = ? AND status = 'approved' AND expires > ?",
            (call, time.time()),
        ).rowcount
        row = self._row(call)
        if not claimed:
            answer = {"id": call, "status": self._status(row)}
            if row["reason"]:
                answer["reason"] = row["reason"]
            if row["result"]:
                answer["result"] = json.loads(row["result"])
            return answer
        try:
            result = self.tools[row["tool"]][0](**json.loads(row["args"]))
            status, saved = "done", json.dumps(result, default=str)
        except Exception as error:  # it may have half worked, so never retry by itself
            status, saved = "failed", json.dumps(f"{type(error).__name__}: {error}")
        self.db.execute("UPDATE calls SET status = ?, result = ? WHERE id = ?", (status, saved, call))
        self._log(call, status, saved)
        return {"id": call, "status": status, "result": json.loads(saved)}

    def decide(self, call, approve, by, reason=""):
        """Record a person's answer. Returns False if it came too late."""
        status = "approved" if approve else "rejected"
        changed = self.db.execute(
            "UPDATE calls SET status = ?, by = ?, reason = ? WHERE id = ? AND status = 'waiting' AND expires > ?",
            (status, by, reason, call, time.time()),
        ).rowcount
        if changed:
            self._log(call, status, f"by {by}" + (f": {reason}" if reason else ""))
        return bool(changed)

    def waiting(self):
        return self.db.execute(
            "SELECT * FROM calls WHERE status = 'waiting' AND expires > ? ORDER BY id", (time.time(),)
        ).fetchall()

    def _problem(self, name, args):
        if not isinstance(name, str) or name not in self.tools:
            return f"unknown tool; available: {sorted(self.tools)}"
        if not isinstance(args, dict):
            return "arguments must be an object"
        signature = inspect.signature(self.tools[name][0])
        try:
            signature.bind(**args)
        except TypeError as error:
            return str(error)
        for key, value in args.items():
            wanted = signature.parameters[key].annotation if key in signature.parameters else None
            if wanted in (str, int, float, bool):
                numbers = (int, float) if wanted is float else wanted
                if not isinstance(value, numbers) or (isinstance(value, bool) and wanted is not bool):
                    return f"{key} must be {NAMES[wanted]}"
        return None

    def _row(self, call):
        row = self.db.execute("SELECT * FROM calls WHERE id = ?", (call,)).fetchone()
        if row is None:
            raise KeyError(f"no call {call}")
        return row

    @staticmethod
    def _status(row):
        late = row["status"] in ("waiting", "approved") and row["expires"] <= time.time()
        return "expired" if late else row["status"]

    def _log(self, call, event, detail):
        self.db.execute("INSERT INTO log VALUES (?, ?, ?, ?)", (time.time(), call, event, detail))


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("db")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("waiting", help="show the calls that need an answer")
    commands.add_parser("log", help="show everything that happened")
    for name in ("approve", "reject"):
        command = commands.add_parser(name)
        command.add_argument("call", type=int)
        command.add_argument("--by", required=True, help="who decided")
        command.add_argument("--reason", default="")
    args = parser.parse_args()
    if not os.path.exists(args.db):
        parser.error(f"no such file: {args.db}")
    gate = Gate(args.db)
    if args.command == "waiting":
        for row in gate.waiting():
            print(f"{row['id']}  {row['tool']}  {row['args']}")
    elif args.command == "log":
        for row in gate.db.execute("SELECT * FROM log ORDER BY rowid"):
            when = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(row["at"]))
            print(f"{when}  {row['call'] or '-'}  {row['event']}  {row['detail']}")
    elif gate.decide(args.call, args.command == "approve", args.by, args.reason):
        print(f"call {args.call}: {'approved' if args.command == 'approve' else 'rejected'}")
    else:
        sys.exit(f"call {args.call} is not waiting for an answer")


if __name__ == "__main__":
    main()
