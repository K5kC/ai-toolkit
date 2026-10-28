# Prompt caching

Companion code for the "Prompt Caching - How Claude Reuses Context Efficiently" episode.

A sample `rental_agreement.txt` (a made-up lease, about 5K tokens) is included. Swap in any longer plain-text document (it must be above the model's
minimum cacheable prefix). Then:

    cp .env.example .env        # paste your own Anthropic key into .env
    uv run cache_demo.py

Example run: `write=5182 read=0 new=14`, then `write=0 read=5182 new=11`. Call 1 writes the
agreement to the cache; call 2 reads it back. In short: call 1 prints a large `write`; call 2 prints a large
`read`, `write=0` and a small `new`.

## Using a Vocareum (or other gateway) key

No code change. In `.env`, put the Vocareum key (`voc-...`) in `ANTHROPIC_API_KEY` and
uncomment `ANTHROPIC_BASE_URL` (Vocareum: `https://claude.vocareum.com`). Leave the base URL
unset to call Anthropic directly with your own key. If the gateway rejects the default model,
set `CLAUDE_MODEL` in `.env` to one it allows.

A gateway has to pass `cache_control` through for this demo to show anything. If both calls
print `read=0`, the gateway is stripping it, so run against Anthropic direct.
