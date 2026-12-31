# /// script
# requires-python = ">=3.9"
# ///
"""Check calculate.py against known networks: uv run test_calculate.py"""
import unittest

from calculate import PRESETS, calculate, parse_input


def total(name):
    size, layers = PRESETS[name]
    return sum(row[2] for row in calculate(parse_input(size), layers.split()))


class CalculateTest(unittest.TestCase):
    def test_known_totals(self):
        self.assertEqual(total("lenet5"), 61_706)
        self.assertEqual(total("vgg16"), 138_357_544)

    def test_alexnet_sizes(self):
        size, layers = PRESETS["alexnet"]
        shapes = [row[1] for row in calculate(parse_input(size), layers.split())]
        self.assertEqual(shapes[0], (55, 55, 96))
        self.assertEqual(shapes[7], (6, 6, 256))

    def test_stride_rounds_down(self):
        rows = calculate((224, 224, 3), ["conv:64,7,2,3"])
        self.assertEqual(rows[0][1:], ((112, 112, 64), 64 * (7 * 7 * 3 + 1)))

    def test_defaults(self):
        self.assertEqual(calculate((6, 6, 1), ["conv:1,3"])[0][1], (4, 4, 1))
        self.assertEqual(calculate((6, 6, 1), ["pool:2"])[0][1], (3, 3, 1))
        self.assertEqual(calculate((7, 7, 1), ["pool:3,2"])[0][1], (3, 3, 1))

    def test_width_and_height_can_differ(self):
        self.assertEqual(calculate((10, 6, 1), ["conv:2,3"])[0][1], (8, 4, 2))

    def test_global_average_pooling(self):
        rows = calculate((7, 7, 1024), ["gap", "dense:1000"])
        self.assertEqual([row[1:] for row in rows], [((1024,), 0), ((1000,), 1_025_000)])

    def test_mistakes_are_explained(self):
        for layers in (["conv:8"], ["blur:3"], ["pool:0"], ["conv:8,9"], ["dense:4", "pool:2"], ["conv:a,3"], ["dense:0"]):
            with self.subTest(layers), self.assertRaises(ValueError) as caught:
                calculate((6, 6, 1), layers)
            self.assertIn(layers[-1], str(caught.exception))
        for size in ("32x32", "0x4x1", "big"):
            with self.subTest(size), self.assertRaises(ValueError):
                parse_input(size)


if __name__ == "__main__":
    unittest.main()
