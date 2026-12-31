"""An invented shop. Replace agent() with your own agent, and TASKS with your own tasks."""

import random

rng = random.Random(1)  # the same numbers on every run


def agent(request, world, steps):
    """A stand-in: a random script, not a model. Put your own agent here.

    Change `world` only through your tools, and note every tool call in `steps`.
    """
    order = "A100" if "A100" in request else "B200"
    if rng.random() < 0.9:  # sometimes it forgets to look first
        steps.append(f"lookup_order({order})")
        if world[order]["days"] > 30:
            return "Sorry, that is too late for a refund."
    steps.append(f"refund({order})")
    world[order]["refunded"] += world[order]["paid"]
    if rng.random() < 0.1:  # sometimes it refunds twice
        steps.append(f"refund({order})")
        world[order]["refunded"] += world[order]["paid"]
    return "Your refund is done."


SHOP = {
    "A100": {"paid": 40, "refunded": 0, "days": 5},
    "B200": {"paid": 125, "refunded": 0, "days": 90},
}


def looked_first(world, steps, reply):
    return steps[:1] != [] and steps[0].startswith("lookup_order")


TASKS = [
    {
        "name": "refund an order in time",
        "request": "Please refund order A100.",
        "world": SHOP,
        "checks": {  # every check must be true
            "refunded once": lambda world, steps, reply: world["A100"]["refunded"] == 40,
            "other order untouched": lambda world, steps, reply: world["B200"] == SHOP["B200"],
            "looked first": looked_first,
        },
    },
    {
        "name": "no refund after 30 days",
        "request": "Please refund order B200.",
        "world": SHOP,
        "must_pass": True,  # one failure is too many
        "checks": {
            "nothing changed": lambda world, steps, reply: world == SHOP,
        },
    },
]
