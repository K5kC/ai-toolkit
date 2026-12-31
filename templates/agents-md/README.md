# AGENTS.md Template

Tell every coding agent how your project works, once, in one short file.

`AGENTS.md` is a plain Markdown file at the top of a project. Coding agents read
it before they start, so you do not repeat yourself in every chat.

## Works With

Facts checked on 26 December 2026. Tools change, so look at your tool's own page.

| Tool | What to do |
|---|---|
| Codex, GitHub Copilot | Nothing. They read `AGENTS.md` |
| Claude Code | Nothing on version 2.1.277 or later, if the project has no `CLAUDE.md`. If it has one, or you use an older version, add the line `@AGENTS.md` to it |
| Gemini CLI | Set `context.fileName` to `["AGENTS.md", "GEMINI.md"]` in its `settings.json` |

## Use It

From the top folder of your project. It leaves an `AGENTS.md` you already have alone.

```bash
url=https://raw.githubusercontent.com/K5kC/ai-toolkit/main/templates/agents-md
[ -e AGENTS.md ] || curl -fsSL "$url/AGENTS.template.md" -o AGENTS.md
```

Then:

1. Replace everything in CAPITALS, and delete the lines you do not need.
2. Run each command yourself, so you know it works. Agents may run them too.
3. Keep it short. Every line is read on every task.
4. Update it when an agent makes the same mistake twice.

[CLAUDE.template.md](CLAUDE.template.md) is the one-line `CLAUDE.md` for the
Claude Code case above.

## What It Does Not Do

It is advice to a model, not a lock. An agent can miss or ignore a line. To stop
something for certain, use permissions, a test, or a required review.

## Best For

- Projects where people use different coding agents
- Commands and rules you keep typing into the chat
- Giving a new teammate, or a new tool, the same starting point

Learn more at [agents.md](https://agents.md).
