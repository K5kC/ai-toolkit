# CNN Calculator

Describe the layers of an image network and see each output size, the parameters
and the memory, before you write any model code.

## Works With

Plain Python with no dependencies. No model and no API key. It counts any network
that is a single line of convolution, pooling and dense layers, whatever library
you build it in later.

## Run

Uses [uv](https://docs.astral.sh/uv/).

```bash
cd tools/cnn-calculator

uv run calculate.py --preset vgg16          # also lenet5 and alexnet
uv run calculate.py --input 32x32x3 --batch 50 conv:16,3,1,1 pool:2 conv:32,3,1,1 pool:2 dense:10
uv run test_calculate.py                    # the tests
```

The second command prints:

```text
layer             output             parameters   output MB
input             32 x 32 x 3
conv:16,3,1,1     32 x 32 x 16              448        3.28
pool:2            16 x 16 x 16                0        0.82
conv:32,3,1,1     16 x 16 x 32            4,640        1.64
pool:2            8 x 8 x 32                  0        0.41
dense:10          10                     20,490        0.00

parameters: 25,578  (0.1 MB)
layer outputs for a batch of 50: 6.1 MB
```

## Layers

| Write | Meaning |
|---|---|
| `conv:16,3,1,1` | 16 filters of 3 x 3, stride 1, padding 1. The last two are optional: 1 and 0 |
| `pool:2` | 2 x 2 pooling. Add a stride and padding if you need them: `pool:3,2,1` |
| `gap` | global average pooling, one number per channel |
| `dense:10` | 10 units, each connected to every input |

If a filter doesn't fit, the script tells you which layer is wrong.

## What It Does Not Do

- **Branches and skip connections.** Networks such as GoogLeNet and ResNet are not a
  single line of layers.
- **Total training memory.** That also includes gradients, optimiser state and your
  library's own overhead. Use the numbers to compare designs.
- **AlexNet's split over two cards.** The original has about 61 million parameters.
  The preset connects everything and has about 62 million.

## Best For

- Finding the layer that makes a network too big
- Checking the input size of your first dense layer
- Seeing what a larger image or batch costs
