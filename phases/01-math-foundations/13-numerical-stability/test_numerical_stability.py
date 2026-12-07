import math
import unittest
from numerical_stability import (
    variance_naive, variance_stable, logsumexp_stable, softmax_stable, cross_entropy_stable,
)

class TestNumericalStability(unittest.TestCase):
    def test_variance_contract(self):
        values = [1e6, 1e6 + 1, 1e6 + 2]
        naive = variance_naive(values)
        stable = variance_stable(values)
        self.assertIsInstance(naive, float)
        self.assertAlmostEqual(naive, -65536.0, places=1)
        self.assertAlmostEqual(stable, 2.0 / 3.0, places=12)

    def test_softmax_and_logsumexp(self):
        values = [1000.0, 1001.0, 1002.0]
        sm = softmax_stable(values)
        self.assertAlmostEqual(sum(sm), 1.0, places=12)
        self.assertTrue(math.isfinite(logsumexp_stable(values)))

    def test_cross_entropy(self):
        loss = cross_entropy_stable([2.0, 0.0], [1.0, 0.0])
        expected = -math.log(math.exp(2.0) / (math.exp(2.0) + 1.0))
        self.assertAlmostEqual(loss, expected, places=12)

    def test_error_rules(self):
        for fn in (logsumexp_stable, softmax_stable):
            with self.assertRaises(ValueError): fn[])
            with self.assertRaises(ValueError): fn[float('nan')])
            with self.assertRaises(ValueError): fn[float('inf')]
        with self.assertRaises(ValueError): cross_entropy_stable([], [])
        with self.assertRaises(ValueError): cross_entropy_stable([float('nan')], [1.0])

if __name__ == '__main__':
    unittest.main()