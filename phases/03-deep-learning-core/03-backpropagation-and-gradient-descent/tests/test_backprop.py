import unittest
from code.backprop import GradientDescent, mse_grad

class TestBackprop(unittest.TestCase):
    def test_step(self):
        gd = GradientDescent(0.1); self.assertEqual(gd.step([1.0, 2.0], [0.5, -0.5]), [0.95, 2.05])
    def test_mse(self):
        self.assertEqual(mse_grad(1.0, 0.5), -1.0)

if __name__ == '__main__':
    unittest.main()
