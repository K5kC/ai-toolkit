# /// script
# requires-python = ">=3.9"
# ///
"""Work out the output size, parameters and memory of a CNN, layer by layer.

Runs locally: no API key and no deep learning library.

    uv run calculate.py --preset vgg16
    uv run calculate.py --input 32x32x3 conv:16,3,1,1 pool:2 conv:32,3,1,1 pool:2 dense:10

Layers (stride and padding are optional):

    conv:FILTERS,SIZE,STRIDE,PADDING    stride 1 and padding 0 by default
    pool:SIZE,STRIDE,PADDING            stride equals the size by default
    gap                                 global average pooling
    dense:UNITS                         flattens its input first
"""

import argparse
import math

PRESETS = {
    "lenet5": ("32x32x1", "conv:6,5 pool:2 conv:16,5 pool:2 dense:120 dense:84 dense:10"),
    "alexnet": (
        "227x227x3",
        "conv:96,11,4 pool:3,2 conv:256,5,1,2 pool:3,2 conv:384,3,1,1 conv:384,3,1,1 "
        "conv:256,3,1,1 pool:3,2 dense:4096 dense:4096 dense:1000",
    ),
    "vgg16": (
        "224x224x3",
        "conv:64,3,1,1 conv:64,3,1,1 pool:2 conv:128,3,1,1 conv:128,3,1,1 pool:2 "
        "conv:256,3,1,1 conv:256,3,1,1 conv:256,3,1,1 pool:2 "
        "conv:512,3,1,1 conv:512,3,1,1 conv:512,3,1,1 pool:2 "
        "conv:512,3,1,1 conv:512,3,1,1 conv:512,3,1,1 pool:2 "
        "dense:4096 dense:4096 dense:1000",
    ),
}


def parse_input(text):
    try:
        width, height, channels = (int(part) for part in text.lower().split("x"))
    except ValueError:
        raise ValueError(f"write the input as WIDTHxHEIGHTxCHANNELS, not {text!r}") from None
    if min(width, height, channels) < 1:
        raise ValueError("every input dimension must be at least 1")
    return width, height, channels


def parse_layer(text):
    """Turn 'conv:16,3,1,1' into ('conv', [16, 3, 1, 1])."""
    kind, _, rest = text.partition(":")
    try:
        values = [int(part) for part in rest.split(",")] if rest else []
    except ValueError:
        raise ValueError(f"{text!r}: use whole numbers") from None
    allowed = {"conv": (2, 4), "pool": (1, 3), "gap": (0, 0), "dense": (1, 1)}
    if kind not in allowed:
        raise ValueError(f"{text!r}: the layer must be conv, pool, gap or dense")
    low, high = allowed[kind]
    if not low <= len(values) <= high:
        raise ValueError(f"{text!r}: wrong number of values")
    if kind == "conv":
        values += [1, 0][len(values) - 2 :]
    if kind == "pool":
        values += [values[0], 0][len(values) - 1 :]
    if any(v < 1 for v in values[:-1]) or (values and values[-1] < (kind == "dense")):
        raise ValueError(f"{text!r}: sizes and strides start at 1, padding at 0")
    return kind, values


def slide(length, size, stride, padding):
    """Positions a filter can take: (n + 2p - f) / s, rounded down, plus 1."""
    if size > length + 2 * padding:
        raise ValueError(f"a {size}-wide filter does not fit on {length} pixels with padding {padding}")
    return (length + 2 * padding - size) // stride + 1


def apply(shape, kind, values):
    """Return (output shape, parameters) for one layer."""
    if kind == "dense":
        inputs, units = math.prod(shape), values[0]
        return (units,), units * (inputs + 1)
    if len(shape) != 3:
        raise ValueError(f"{kind} cannot follow a dense layer")
    width, height, channels = shape
    if kind == "gap":
        return (channels,), 0
    size, stride, padding = values[-3:]
    out = slide(width, size, stride, padding), slide(height, size, stride, padding)
    if kind == "pool":
        return (*out, channels), 0
    filters = values[0]
    return (*out, filters), filters * (size * size * channels + 1)


def calculate(shape, layers):
    rows = []
    for text in layers:
        try:
            shape, parameters = apply(shape, *parse_layer(text))
        except ValueError as problem:
            message = str(problem)
            raise ValueError(message if message.startswith(repr(text)) else f"{text!r}: {message}") from None
        rows.append((text, shape, parameters))
    return rows


def megabytes(values, size):
    return values * size / 1e6


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("layers", nargs="*", help="for example conv:16,3,1,1 pool:2 dense:10")
    parser.add_argument("--input", help="WIDTHxHEIGHTxCHANNELS, for example 224x224x3")
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("--batch", type=int, default=1, help="images per batch")
    parser.add_argument("--bytes", type=int, default=4, help="bytes per number (2 for 16-bit)")
    args = parser.parse_args()
    if args.preset and args.layers:
        parser.error("use either --preset or your own layers")
    if not args.preset and not (args.layers and args.input):
        parser.error("give --input and at least one layer, or --preset")
    if args.batch < 1 or args.bytes < 1:
        parser.error("--batch and --bytes must be at least 1")

    size, layers = args.input, args.layers
    if args.preset:
        size, layers = args.input or PRESETS[args.preset][0], PRESETS[args.preset][1].split()
    try:
        shape = parse_input(size)
        rows = calculate(shape, layers)
    except ValueError as problem:
        parser.error(str(problem))

    print(f"{'layer':<18}{'output':<16}{'parameters':>13}{'output MB':>12}")
    print(f"{'input':<18}{' x '.join(map(str, shape)):<16}")
    for text, out, parameters in rows:
        mb = megabytes(math.prod(out) * args.batch, args.bytes)
        print(f"{text:<18}{' x '.join(map(str, out)):<16}{parameters:>13,}{mb:>12,.2f}")
    total = sum(row[2] for row in rows)
    outputs = sum(math.prod(row[1]) for row in rows) * args.batch
    print(f"\nparameters: {total:,}  ({megabytes(total, args.bytes):,.1f} MB)")
    print(f"layer outputs for a batch of {args.batch}: {megabytes(outputs, args.bytes):,.1f} MB")
