# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "torch"]
# ///
"""Train a tiny transformer that spells words backwards, then take a part away.

Takes less than a minute on a laptop. No download of a model and no API key.

    uv run train.py
    uv run train.py lemon cake --look             # where does it look?
    uv run train.py --without places              # or attention, or thinking
"""

import argparse

import torch
from torch import nn

SIGNS = "abcdefghijklmnopqrstuvwxyz>."
LONGEST = 14  # six letters, an arrow, six letters and a full stop


class Layer(nn.Module):
    def __init__(self, size, without):
        super().__init__()
        self.look = nn.MultiheadAttention(
            size, 4, batch_first=True)
        self.think = nn.Sequential(
            nn.Linear(size, 4 * size), nn.GELU(),
            nn.Linear(4 * size, size))
        self.norm1 = nn.LayerNorm(size)
        self.norm2 = nn.LayerNorm(size)
        self.without = without
        self.seen = None  # who looked at whom, for --look

    def forward(self, x, hidden):
        if self.without != "attention":
            y = self.norm1(x)
            found, self.seen = self.look(y, y, y, attn_mask=hidden, average_attn_weights=False)
            x = x + found
        if self.without != "thinking":
            x = x + self.think(self.norm2(x))
        return x


class Transformer(nn.Module):
    def __init__(self, without=None, size=64, layers=2):
        super().__init__()
        self.letter = nn.Embedding(len(SIGNS), size)
        self.place = nn.Embedding(LONGEST, size)
        self.layers = nn.ModuleList(
            Layer(size, without) for _ in range(layers))
        self.without = without
        self.score = nn.Linear(size, len(SIGNS))

    def forward(self, ids):
        n = ids.shape[1]
        x = self.letter(ids)
        if self.without != "places":
            x = x + self.place(torch.arange(n))
        # nobody may look at later letters
        hidden = torch.ones(n, n).triu(1).bool()
        for layer in self.layers:
            x = layer(x, hidden)
        return self.score(x)


def examples(count, letters):
    """Random words such as `cake>ekac.`"""
    word = torch.randint(0, 26, (count, letters))
    arrow = torch.full((count, 1), 26)
    end = torch.full((count, 1), 27)
    return torch.cat([word, arrow, word.flip(1), end], 1)


def train(model, steps=1500):
    learn = torch.optim.AdamW(model.parameters(), 2e-3)
    for step in range(steps):
        letters = 3 + step % 4  # words of 3 to 6 letters
        ids = examples(128, letters)
        guess = model(ids[:, :-1])[:, letters:]
        loss = nn.functional.cross_entropy(
            guess.flatten(0, 1), ids[:, letters + 1:].flatten())
        learn.zero_grad()
        loss.backward()
        learn.step()


@torch.no_grad()
def spell_backwards(model, word):
    text = word + ">"
    while text[-1] != "." and len(text) < LONGEST:
        ids = torch.tensor([[SIGNS.index(c) for c in text]])
        text += SIGNS[model(ids)[0, -1].argmax()]
    return text


def show_look(model, word):
    """The clearest head of the last layer: which letter it reads for each one it writes."""
    n = len(word)
    ids = torch.tensor([[SIGNS.index(c) for c in word + ">" + word[::-1]]])
    with torch.no_grad():
        model(ids)
    heads = model.layers[-1].seen[0][:, n:2 * n, :n]
    head = heads[heads.max(-1).values.mean(-1).argmax()]
    print("\nwrites   looks at (percent)")
    print("        " + "".join(f"{c:>5}" for c in word))
    for letter, row in zip(word[::-1], head):
        print(f"   {letter}    " + "".join(f"{100 * v:5.0f}" for v in row.tolist()))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("words", nargs="*", default=["cake", "tea", "garden"])
    parser.add_argument("--without", choices=["places", "attention", "thinking"])
    parser.add_argument("--look", action="store_true", help="show where the model looks")
    args = parser.parse_args()
    for word in args.words:
        if not (3 <= len(word) <= 6 and all(c in SIGNS[:26] for c in word)):
            parser.error(f"'{word}': use 3 to 6 small letters from a to z")

    torch.manual_seed(0)
    model = Transformer(args.without)
    train(model)
    for word in args.words:
        print(spell_backwards(model, word))

    torch.manual_seed(99)
    print("\nNew words without a mistake:")
    for letters in (3, 4, 5, 6):
        words = examples(300, letters)
        ids = words[:, :letters + 1]
        with torch.no_grad():
            while ids.shape[1] < words.shape[1]:
                ids = torch.cat([ids, model(ids)[:, -1:].argmax(-1)], 1)
        print(f"  {letters} letters: {(ids == words).all(1).float().mean():.0%}")
    if args.look and args.without != "attention":
        show_look(model, args.words[-1])


if __name__ == "__main__":
    main()
