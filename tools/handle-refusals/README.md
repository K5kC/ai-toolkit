# Handle Refusals

Notice when Claude's API declines a request, and show a useful message instead of an empty
answer.

A declined request comes back as a normal success, with `stop_reason` set to `refusal`. Code
that only catches errors misses it.

## Works With

Claude through Anthropic's Python client. It tries another Claude model once, with a beta
feature of the API.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/handle-refusals

uv run test_ask.py    # written replies, no key and no bill

ant auth login        # or set ANTHROPIC_API_KEY
uv run ask.py "How do I prevent buffer overflows in C?"
```

The sign-in uses Anthropic's
[ant CLI](https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart).

`ask.py` has been tested with written replies only, not with the real API.

## Best For

- Apps about security, biology, mathematics or AI research, where harmless requests can be
  declined too
- Counting refusals separately from errors
