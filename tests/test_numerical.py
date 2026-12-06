import unittest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../phases/01-math-foundations/13-numerical-stability/code')))
from numerical import *

class TestNumerical(unittest.TestCase):
    def test_float_inequality(self):
        self.assertNotEqual(0.1 + 0.2, 0.3)
        self.assertTrue(abs((0.1 + 0.2) - 0.3) < 1e-12)

    def test_softmax_stable(self):
        res = softmax_stable([1000.0, 1001.0, 1002.0])
        self.assertFalse(np.any(np.isnan(res)))
        self.assertAlmostEqual(float(np.sum(res)), 1.0, places=6)

    def test_logsumexp_stable(self):
        res = logsumexp_stable([-1000.0, -1001.0])
        self.assertTrue(np.isfinite(res))
        expected = -1000.0 + np.log(1 + np.exp(-1))
        self.assertAlmostEqual(float(res), float(expected), places=6)

    def test_cross_entropy_stable(self):
        loss = cross_entropy_stable([1000.0, 1001.0, 1002.0], 2)
        self.assertTrue(np.isfinite(loss))

    def test_gradient(self):
        rel_err = check_gradient(lambda x: np.sum(x**2), np.array([1.0, 2.0]), np.array([2.0, 4.0]))
        self.assertLess(rel_err, 1e-6)

    def test_fp16(self):
        val = 1.0 + 2**-11
        self.assertAlmostEqual(float(float32_to_float16_round(np.float32(val))), 1.0, places=4)

    def test_bf16(self):
        val = 1.0 + 2**-8
        self.assertAlmostEqual(float(simulate_bfloat16(np.float32(val))), 1.0, places=2)

    def test_clip(self):
        clipped = clip_by_norm(np.array([3.0, 4.0]), 4.0)
        self.assertAlmostEqual(float(np.linalg.norm(clipped)), 4.0, places=6)

    def test_nan_inf(self):
        with self.assertRaises(ValueError): check_tensor(np.array([1.0, np.nan]))
        with self.assertRaises(ValueError): check_tensor(np.array([1.0, np.inf]))

    def test_var_catastrophic(self):
        x = np.array([1e8, 1e8 + 1, 1e8 + 2], dtype=np.float32)
        self.assertTrue(abs(variance_naive(x) - 2/3) > 0.5)
        
    def test_welford(self):
        x = np.array([1e8, 1e8 + 1, 1e8 + 2])
        self.assertAlmostEqual(welford_variance(x, ddof=0), 2/3, places=6)
        self.assertAlmostEqual(welford_variance(x, ddof=1), 1.0, places=6)

if __name__ == '__main__':
    unittest.main()
