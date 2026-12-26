# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""An invented shop whose agent may look up orders but must ask before big refunds.

The calls are written by hand. In your agent, a model would send them.

    uv run demo.py
"""

import os
import tempfile

from gate import Gate

path = os.path.join(tempfile.mkdtemp(), "gate.db")
gate = Gate(path)


@gate.tool(rule="run")
def order_status(order: str):
    return {"order": order, "status": "delivered"}


@gate.tool(rule=lambda order, amount: "run" if 0 < amount <= 20 else "ask" if amount > 0 else "deny")
def refund(order: str, amount: float):
    return f"paid back {amount} for {order}"


print("look up:     ", gate.request("order_status", {"order": "A100"}))
print("small refund:", gate.request("refund", {"order": "A100", "amount": 5}))
print("wrong type:  ", gate.request("refund", {"order": "A100", "amount": "80"}))
print("unknown tool:", gate.request("delete_customer", {"id": 1}))

big = gate.request("refund", {"order": "A100", "amount": 80})
print("big refund:  ", big)
print("still waits: ", gate.resume(big["id"]))

# A person answers later, from any process that can open the same file.
Gate(path).decide(big["id"], approve=True, by="noor")
print("approved:    ", gate.resume(big["id"]))
print("run again:   ", gate.resume(big["id"]))
