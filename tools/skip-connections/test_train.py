# /// script
# requires-python = ">=3.9"
# dependencies = ["numpy"]
# ///
"""Compare the hand-written gradients with measured slopes: uv run test_train.py"""
import unittest

import numpy as np

from train import loss_and_gradients, start, train


class TrainTest(unittest.TestCase):
    def test_gradients(self):
        for skip in (False, True):
            params = start(3, 5, skip, np.random.default_rng(0))
            _, grads = loss_and_gradients(params, skip)
            for p, grad in zip(params, grads):
                for index in np.ndindex(p.shape):
                    old = p[index]
                    p[index] = old + 1e-6
                    up = loss_and_gradients(params, skip)[0]
                    p[index] = old - 1e-6
                    down = loss_and_gradients(params, skip)[0]
                    p[index] = old
                    self.assertAlmostEqual((up - down) / 2e-6, grad[index], places=5)

    def test_training_lowers_the_loss(self):
        for skip in (False, True):
            self.assertLess(train(3, skip, 0, steps=300), train(3, skip, 0, steps=1) / 10)


if __name__ == "__main__":
    unittest.main()
