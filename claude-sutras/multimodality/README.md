# Multimodality

Companion code for the "Multimodality - How Claude Sees Images" episode.

Put a photo of any receipt next to the script as `receipt.jpg` (a JPEG; for PNG, GIF or
WebP change `media_type` to match), then:

    cp .env.example .env        # paste your own Anthropic key into .env
    uv run receipt_demo.py

Expected shape: the reply lists each item with its price and the total before tip, then
a final `input_tokens = ...` line. The photo is counted as input tokens, and the number
follows the image's pixel dimensions, not its file size.

## Using a Vocareum key

Put the `voc-...` key in `.env`, then in `receipt_demo.py` swap the `client = ...` line for
the commented one below it. That is the only change. If the gateway rejects the model, edit
`MODEL` at the top.
