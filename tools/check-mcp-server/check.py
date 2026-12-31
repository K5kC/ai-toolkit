# /// script
# requires-python = ">=3.11"
# dependencies = ["mcp==2.4.1"]
# ///
"""Read what an MCP server tells your model, and find out when it changes.

    uv run check.py show -- uv run server.py          # read the text
    uv run check.py save shop.json -- uv run server.py    # keep what you approved
    uv run check.py compare shop.json -- uv run server.py # exit 1 if it changed

Instead of a command you can give the URL of a Streamable HTTP server.
WARNING: a command is really started, with your user's rights.
"""

import argparse
import asyncio
import difflib
import json
import os
import sys

from mcp import Client, StdioServerParameters


def visible(text):
    """Show hidden characters, such as zero-width spaces, as escape codes."""
    return "".join(
        c if c.isprintable() or c == "\n" else c.encode("unicode_escape").decode() for c in text
    )


async def read(target, env):
    """Return the server's instructions and tools as plain data."""
    if len(target) == 1 and target[0].startswith(("http://", "https://")):
        server = target[0]
    else:
        server = StdioServerParameters(command=target[0], args=target[1:], env=env)
    tools, cursor, seen = {}, None, set()
    async with Client(server) as client:
        while True:
            page = await client.list_tools(cursor=cursor)
            for tool in page.tools:
                if tool.name in tools:
                    raise ValueError(f"two tools are called {tool.name!r}")
                tools[tool.name] = tool.model_dump(mode="json", by_alias=True, exclude_none=True)
            cursor = page.next_cursor
            if cursor is None:
                return {"instructions": client.instructions or "", "tools": tools}
            if cursor in seen:
                raise ValueError("the server repeats the same page of tools")
            seen.add(cursor)


def show(found):
    if found["instructions"]:
        print("server instructions:\n  " + visible(found["instructions"]).replace("\n", "\n  "))
    for name, tool in sorted(found["tools"].items()):
        hints = tool.get("annotations", {})
        # A missing hint means "may change things", as the specification says.
        kind = "says it only reads" if hints.get("readOnlyHint") else "may change things"
        print(f"\n{visible(name)} ({kind})")
        print("  " + visible(tool.get("description", "(no description)")).replace("\n", "\n  "))
        schema = tool.get("inputSchema", {})
        print("  input:", visible(json.dumps(schema.get("properties", {}), ensure_ascii=False)))


def lines(value):
    return visible(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False)).splitlines()


def compare(old, new):
    """Print every difference and return how many there are."""
    pairs = [("server instructions", old["instructions"], new["instructions"])]
    for name in sorted(old["tools"].keys() | new["tools"].keys()):
        pairs.append((f"tool {name}", old["tools"].get(name), new["tools"].get(name)))
    count = 0
    for label, a, b in pairs:
        if a == b:
            continue
        count += 1
        word = "NEW" if a is None else "REMOVED" if b is None else "CHANGED"
        print(f"{word}: {visible(label)}")
        before, after = [] if a is None else lines(a), [] if b is None else lines(b)
        for line in list(difflib.unified_diff(before, after, lineterm="", n=0))[2:]:
            if not line.startswith("@@"):
                print("  " + line)
    return count


def main():
    if "--" not in sys.argv:
        sys.exit("Put the server's command or URL after --, for example: -- uv run server.py")
    split = sys.argv.index("--")
    target = sys.argv[split + 1 :]
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("action", choices=["show", "save", "compare"])
    parser.add_argument("file", nargs="?", help="where the approved text is kept")
    parser.add_argument("--env", action="append", default=[], metavar="NAME",
                        help="pass this environment variable to the server")
    parser.add_argument("--timeout", type=float, default=60, help="seconds to wait")
    args = parser.parse_args(sys.argv[1:split])
    if not target:
        parser.error("no command or URL after --")
    if (args.action == "show") == bool(args.file):
        parser.error("show takes no file; save and compare need one")
    missing = [name for name in args.env if name not in os.environ]
    if missing:
        parser.error(f"not set: {', '.join(missing)}")

    old = None
    if args.action == "compare":
        try:
            with open(args.file, encoding="utf-8") as f:
                old = json.load(f)
            old["instructions"], old["tools"].keys()
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
            print(f"cannot use {args.file}: {error!r}", file=sys.stderr)
            return 2
    env = {name: os.environ[name] for name in args.env}
    try:
        new = asyncio.run(asyncio.wait_for(read(target, env), args.timeout))
    except Exception as error:
        while hasattr(error, "exceptions"):  # an exception group: show the first cause
            error = error.exceptions[0]
        print(f"could not read the server: {error!r}", file=sys.stderr)
        return 2

    if args.action == "compare":
        count = compare(old, new)
        print(f"{count} change(s). Read them before you use the server again." if count
              else f"no change in {len(new['tools'])} tool(s)")
        return 1 if count else 0
    show(new)
    if args.action == "save":
        with open(args.file, "w", encoding="utf-8") as f:
            json.dump(new, f, indent=2, sort_keys=True, ensure_ascii=False)
            f.write("\n")
        print(f"\nsaved {len(new['tools'])} tool(s) to {args.file}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
