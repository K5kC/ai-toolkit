# Use a Screen

Watch a model fill in a form by looking at a screenshot and clicking, on a safe practice
page.

## Works With

| Script | Model | Needs |
|---|---|---|
| `small_model.py` | Qwen3.5-0.8B, an open model of about 1.8 GB | nothing, it runs on your computer |
| `claude.py` | Claude with its computer use tool | `ant auth login` or `ANTHROPIC_API_KEY`, and it costs money |
| `test_screen.py` | none, the replies are written in the file | nothing |

All three need Google Chrome. They open a separate, empty browser, so your own tabs and
logins are not touched. The page is a local file, and everything else is blocked.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/use-a-screen

uv run small_model.py                 # asks you before it sends the form
uv run small_model.py --show          # watch the browser
uv run small_model.py --shrink 0.3    # give the model a smaller picture
uv run test_screen.py
```

Output, after answering `y`:

```text
clicked the "Order number" text box at 352, 243
typed   A100
clicked the "It arrived damaged" option at 351, 334
clicked the "Note for the shop" text box at 550, 519
typed   The kettle leaks.
The model wants to send the return. Allow? [y/N] y
clicked the "Send return" button at 277, 574
page says: Return for A100 sent.
```

You write the steps for the small model. It only finds the place to click. Claude gets one
task and plans the steps itself.

With `--shrink 0.3` the clicks miss, and the last line is `page says: nothing`.

`claude.py` has been tested with written replies only, not with the real API. For Claude's
sign-in, see the
[ant CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart).

## Use It for Your Own Page

Change `PAGE` in [screen.py](screen.py). Add `data-ask="delete the order"` to every button
that should wait for a yes. Your program checks this, so the model can't skip it.

This only works on pages you can edit. For other programs, use a separate virtual machine
without your accounts, and let a person approve each risky step.

## Best For

- Seeing what "computer use" means before you pay for it
- Testing the loop, the clicks and the approval step
- Learning why the size of the screenshot matters
