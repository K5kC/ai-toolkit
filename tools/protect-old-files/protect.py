# /// script
# requires-python = ">=3.9"
# ///
"""Claude Code hook: allow new files in a folder, block changes to old ones.

Copy it to .claude/hooks/protect.py in your project, then add the hook from
settings.example.json to .claude/settings.json. The arguments are the folders
to protect, relative to the project folder.
"""
import json
import os
import sys
from pathlib import Path


def block(reason):
    # Exit code 2 stops the edit, and Claude reads this text.
    print(f"protect.py: {reason}", file=sys.stderr)
    sys.exit(2)


def main():
    folders = sys.argv[1:]
    if not folders:
        block("no folder to protect. Name one in the hook's args.")
    try:
        event = json.load(sys.stdin)
        root = Path(os.environ["CLAUDE_PROJECT_DIR"])
        given = event["tool_input"]
        path = given.get("file_path") or given["notebook_path"]
        target = (Path(event.get("cwd", root)) / path).resolve()
    except (ValueError, KeyError, TypeError, AttributeError):
        block("cannot read the event, so the edit is blocked.")

    for name in folders:
        folder = root / name
        if not folder.is_dir():
            block(f"there is no folder {name}. Create it or fix the hook's args.")
        # samefile also catches links and, on a Mac, MIGRATIONS/ for migrations/.
        inside = any(p.exists() and p.samefile(folder) for p in target.parents)
        if inside and target.exists():
            block(f"{target.name} is an old file in {name}/. Add a new file instead.")


if __name__ == "__main__":
    main()
