# Protect Old Files

Let Claude Code add new files to a folder, and stop it from changing the old ones.

Database migrations are the usual case: once one has run, you add a new one and
never edit the old. A line in `CLAUDE.md` only asks for that. This hook is a small
program that runs before each edit and says no.

## Works With

Claude Code 2.1.295 or later, on a computer with Python 3.9 or later as `python3`.
There is no API key and nothing to install.

## Run

First see it work on sample events. Uses [uv](https://docs.astral.sh/uv/).

```bash
cd tools/protect-old-files
uv run test_protect.py
```

## Use It in Your Project

1. Copy [protect.py](protect.py) to `.claude/hooks/protect.py`.
2. Copy the hook from [settings.example.json](settings.example.json) into
   `.claude/settings.json`. If you already have that file, add to it. Do not replace it.
3. Change `migrations` to your folder. To protect several, add one line for each.
4. Start Claude Code in the top folder of the project and check `/hooks`.

Read the script before you use it. A hook runs with your rights on your computer.

## What Happens

| Claude wants to | Answer |
|---|---|
| add a file to the folder | allowed, and your normal permission rules still apply |
| change a file that is already there | blocked, and Claude is told to add a new one |
| edit any other file | allowed, as above |
| edit anything while the hook is broken or the folder is missing | blocked, with the reason |

"Old" means the file exists. So a file that Claude has just added counts as old too,
and you must correct it yourself or delete it first.

## What It Does Not Do

- **Watch shell commands.** `sed`, `mv` or a script can still change the file. Keep a
  check in your build as well.
- **Protect against people**, or against other coding tools.

The tests run the script with sample events. They do not start Claude Code.

## Best For

- Database migrations
- Signed or released files that must stay as they were
- A first hook to read and change
