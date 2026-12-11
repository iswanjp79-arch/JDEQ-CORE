import unittest
from code.optimizers import SGD, Momentum

class TestOptimizers(unittest.TestCase):
    def test_sgd(self):
        opt = SGD(0.1)
        self.assertEqual(opt.step([1.0, 2.0], [0.5, -0.5]), [0.95, 2.05])

    def test_momentum(self):
        opt = Momentum(0.1, 0.9)
        w1 = opt.step([1.0], [1.0])
        self.assertAlmostEqual(w1[0], 0.9)
        w2 = opt.step(w1, [1.0])
        self.assertAlmostEqual(w2[0], 0.71)

if __name__ == '__main__':
    unittest.main()
