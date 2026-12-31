# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Run your agent on a list of tasks, several times each, and check what it really did.

Each try starts with a fresh copy of the world. See example.py for the file you write.
This script needs no key. Your agent may, and then every try costs money.

    uv run score.py example.py
    uv run score.py my_agent.py --tries 5 --only "refund"
"""

import argparse
import copy
import importlib.util
import json
from math import comb


def load(path):
    spec = importlib.util.spec_from_file_location("agent_under_test", path)
    if spec is None:
        raise SystemExit(f"{path} is not a Python file")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for name in ("TASKS", "agent"):
        if not hasattr(module, name):
            raise SystemExit(f"{path} needs {name}. See example.py.")
    return module


def one_try(agent, task):
    """Returns what happened: 'pass', 'fail' or 'error', with the reason."""
    world, steps = copy.deepcopy(task["world"]), []
    try:
        reply = agent(task["request"], world, steps)
    except Exception as problem:  # the agent or its tools broke
        return {"result": "error", "why": f"{type(problem).__name__}: {problem}", "steps": steps, "reply": ""}
    why = [name for name, check in task["checks"].items() if not check(world, steps, reply)]
    return {"result": "fail" if why else "pass", "why": ", ".join(why), "steps": steps, "reply": reply}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("file", help="Python file with TASKS and agent()")
    parser.add_argument("--tries", type=int, default=10, help="tries for each task")
    parser.add_argument("--row", type=int, default=3, help="chance that this many tries in a row work")
    parser.add_argument("--only", default="", help="only tasks with this in their name")
    parser.add_argument("--save", help="write every try to this JSON Lines file")
    args = parser.parse_args()
    if not 1 <= args.row <= args.tries:
        parser.error("--tries must be at least as large as --row, and both at least 1")

    module = load(args.file)
    tasks = [t for t in module.TASKS if args.only.lower() in t["name"].lower()]
    if not tasks:
        raise SystemExit("No task with that name")

    print(f"{'task':34}{'passed':>8}{'errors':>8}{f'{args.row} in a row':>12}")
    record, broken, examples = [], [], []
    for task in tasks:
        tries = [{"task": task["name"], "try": i + 1, **one_try(module.agent, task)}
                 for i in range(args.tries)]
        record += tries
        good = sum(t["result"] == "pass" for t in tries)
        errors = sum(t["result"] == "error" for t in tries)
        chance = comb(good, args.row) / comb(args.tries, args.row)
        must = task.get("must_pass", False)
        print(f"{task['name'][:32] + (' *' if must else ''):34}{f'{good}/{args.tries}':>8}{errors:8}{chance:12.0%}")
        if must and good < args.tries:
            broken.append(task["name"])
        examples += [t for t in tries if t["result"] != "pass"][:1]

    for t in examples:
        print(f"\n{t['task']}, try {t['try']}: {t['result']} ({t['why']})")
        for step in t["steps"]:
            print(f"  - {step}")
        print(f"  reply: {t['reply']}")
    if args.save:
        with open(args.save, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(t, ensure_ascii=False, default=str) + "\n" for t in record)
    if any(t.get("must_pass") for t in tasks):
        print("\n* must always pass:", "FAILED: " + ", ".join(broken) if broken else "ok")
    raise SystemExit(1 if broken else 0)


if __name__ == "__main__":
    main()
