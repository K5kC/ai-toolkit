# Gradient Descent

Change the learning rate and watch training converge, crawl or blow up.

The script learns a taxi's pricing rule from three rides. It starts knowing
nothing and nudges two numbers downhill until the predictions fit.

## Works With

Plain Python and numpy. No model and no API key. The same idea, with far more
numbers to adjust, is how neural networks are trained.

## Run

Uses [uv](https://docs.astral.sh/uv/), which installs the dependency on the fly.

```bash
cd tools/gradient-descent

uv run fit_line.py                          # converges to w=2, b=1
uv run fit_line.py --rate 0.01              # gets there, but slowly
uv run fit_line.py --rate 0.2 --steps 20    # overshoots and blows up
```

The first line of output shows the largest rate this data can take. Change `X`
and `Y` in the script to fit your own points, and that limit changes too.

## Best For

- Seeing why the learning rate matters
- Teaching gradient descent without a framework
- Checking by hand what a training step does
