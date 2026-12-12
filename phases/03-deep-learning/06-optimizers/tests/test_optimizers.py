import unittest
from core.optimizers import SGD, Momentum, Adam, AdamW
class TestOptimizers(unittest.TestCase):
    def test_sgd(self):
        p = [1.0]; g = [1.0]; opt = SGD(lr=0.1)
        opt.step(p, g)
        self.assertAlmostEqual(p[0], 0.9)
    def test_momentum(self):
        p = [1.0]; g = [1.0]; opt = Momentum(lr=0.1)
        opt.step(p, g)
        self.assertAlmostEqual(p[0], 0.9)
    def test_adam(self):
        p = [1.0]; g = [1.0]; opt = Adam(lr=0.1)
        opt.step(p, g)
        self.assertLess(p[0], 1.0)
    def test_adamw(self):
        p = [1.0]; g = [1.0]; opt = AdamW(lr=0.1)
        opt.step(p, g)
        self.assertLess(p[0], 1.0)
