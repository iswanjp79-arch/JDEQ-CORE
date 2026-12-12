import unittest
import math
from core.activations import gelu_exact, gelu_exact_deriv, gelu_tanh, gelu_tanh_deriv, softmax, relu, prelu, prelu_deriv_x, prelu_deriv_alpha

class TestActivations(unittest.TestCase):
    def test_gelu_parity(self):
        for x in [-1.0, 0.0, 1.0, 2.0]:
            self.assertAlmostEqual(gelu_exact(x), gelu_tanh(x), places=3)

    def test_gelu_deriv_numerical(self):
        eps = 1e-6
        for x in [-1.0, 0.5, 2.0]:
            numeric = (gelu_exact(x + eps) - gelu_exact(x - eps)) / (2 * eps)
            self.assertAlmostEqual(gelu_exact_deriv(x), numeric, places=4)

    def test_softmax(self):
        res = softmax([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(res), 1.0)
        self.assertTrue(all(0 <= p <= 1 for p in res))

    def test_relu_zero(self):
        self.assertEqual(relu(0.0), 0.0)

    def test_prelu_grad(self):
        self.assertEqual(prelu_deriv_x(1.0, 0.1), 1.0)
        self.assertEqual(prelu_deriv_x(-1.0, 0.1), 0.1)
        self.assertEqual(prelu_deriv_alpha(1.0), 0.0)
        self.assertEqual(prelu_deriv_alpha(-1.0), -1.0)

if __name__ == '__main__':
    unittest.main()