# Multimodality

Companion code for the "Multimodality - How Claude Sees Images" episode.

Put a photo of any receipt next to the script as `receipt.jpg` (a JPEG; for PNG, GIF or
WebP change `media_type` to match), then:

    cp .env.example .env        # paste your own Anthropic key into .env
    uv run receipt_demo.py

Expected shape: the reply lists each item with its price and the total before tip, then
a final `input_tokens = ...` line. The photo is counted as input tokens, and the number
follows the image's pixel dimensions, not its file size.

## Using a Vocareum (or other gateway) key

No code change. In `.env`, put the Vocareum key (`voc-...`) in `ANTHROPIC_API_KEY` and
uncomment `ANTHROPIC_BASE_URL` (Vocareum: `https://claude.vocareum.com`). Leave the base URL
unset to call Anthropic directly with your own key. If the gateway rejects the default model,
set `CLAUDE_MODEL` in `.env` to one it allows.
