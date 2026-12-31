# Ask a Picture

Ask a small vision-language model about a picture, once with a quick look and once in
detail.

## Works With

SmolVLM 256M, an open model of about 500 MB that runs on a normal laptop. No API key, and
your pictures never leave your machine.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependencies on the fly.

```bash
cd tools/ask-a-picture

uv run ask.py                                       # the sample receipt
uv run ask.py photo.jpg "What is on the table?"
```

Output for the made-up receipt:

```text
What is the total?
  one look,    80 tokens: The total is 10.50.
  in tiles,  1140 tokens: The total is 10.50.
Which item was the most expensive?
  one look,    82 tokens: Orange juice was the most expensive item.
  in tiles,  1142 tokens: Lemon cake was the most expensive item, costing 4.50.
What did this person drink?
  one look,    81 tokens: Lemon cake.
  in tiles,  1141 tokens: This person drank Lemon cake.
```

"In tiles" cuts the picture into pieces and looks at each one. That costs many more
tokens and helps with small details, but not with the last question.

This is a very small model. Don't trust it with anything important.

## Best For

- Seeing what a model can read, and where it only guesses
- Understanding why pictures use so many tokens
