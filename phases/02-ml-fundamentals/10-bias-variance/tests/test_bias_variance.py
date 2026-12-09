import os
import random
import sys
import unittest
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from bias_variance import (
    bagging_predict,
    bias_variance_decomposition,
    demo_learning_curves,
    demo_regularization_sweep,
    fit_polynomial,
    generate_data,
    predict_polynomial,
    true_function,
)

class TestBiasVariance(unittest.TestCase):
    def test_01_true_function(self):
        self.assertAlmostEqual(float(true_function(0.0)), 0.0)
        xs = np.array([1.0, 2.0])
        self.assertTrue(np.allclose(true_function(xs), np.sin(1.5 * xs) + 0.5 * xs))

    def test_02_generate_data_determinism(self):
        x1, y1 = generate_data(30, seed=42)
        x2, y2 = generate_data(30, seed=42)
        self.assertEqual(x1.shape, (30,))
        self.assertTrue(np.allclose(x1, x2))
        self.assertTrue(np.allclose(y1, y2))

    def test_03_global_random_isolation(self):
        py_state = random.getstate()
        np_state = np.random.get_state()
        generate_data(30, seed=42)
        self.assertEqual(random.getstate(), py_state)
        self.assertTrue(np.array_equal(np.random.get_state()[1], np_state[1]))

    def test_04_polynomial_fitting(self):
        x = np.linspace(-2.0, 2.0, 15)
        y = 3.0 * (x ** 2) - 1.5 * x + 2.0
        model = fit_polynomial(x, y, degree=2, lam=0.0)
        preds = predict_polynomial(x, model)
        self.assertTrue(np.allclose(preds, y, atol=1e-6))

    def test_05_intercept_unpenalized_under_ridge(self):
        x = np.array([1.0, 2.0, 3.0, 4.0])
        y = np.array([2.0, 5.0, 10.0, 17.0])
        m_base = fit_polynomial(x, y, degree=2, lam=10.0)
        m_shift = fit_polynomial(x, y + 50.0, degree=2, lam=10.0)
        self.assertAlmostEqual(float(m_shift["w"][0] - m_base["w"][0]), 50.0, places=5)
        self.assertTrue(np.allclose(m_shift["w"][1:], m_base["w"][1:]))

    def test_06_decomposition_invariant(self):
        res = bias_variance_decomposition([4], n_bootstrap=60, seed=42)[0]
        expected = res["bias_sq"] + res["variance"] + res["noise"]
        self.assertTrue(np.allclose(res["total_error"], expected))

    def test_07_zero_noise(self):
        res = bias_variance_decomposition([4], noise_std=0.0, n_bootstrap=60, seed=42)[0]
        self.assertEqual(res["noise"], 0.0)
        self.assertTrue(np.allclose(res["total_error"], res["bias_sq"] + res["variance"]))

    def test_08_default_200_bootstrap(self):
        res = bias_variance_decomposition([3], seed=42)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]["degree"], 3)

    def test_09_learning_curve(self):
        res = demo_learning_curves(sizes=[10, 25], n_runs=10, seed=42)
        self.assertEqual([r["n_samples"] for r in res], [10, 25])
        for rec in res:
            self.assertIn("train_error", rec)
            self.assertIn("test_error", rec)
            self.assertIn("gap", rec)

    def test_10_regularization_sweep(self):
        alphas = [0.01, 1.0, 50.0]
        res = demo_regularization_sweep(alphas=alphas, n_bootstrap=15, seed=42)
        self.assertEqual([r["alpha"] for r in res], alphas)

    def test_11_bagging_reduces_variance(self):
        # JALUR A FIX (I-08): Membandingkan varians agregat antar-bootstrap vs varians rata-rata anggota bootstrap.
        x_tr, y_tr = generate_data(n_samples=50, noise_std=0.5, seed=100)
        x_test = np.linspace(-3, 3, 100)
        bag_aggs = []
        member_var_acc = []
        for idx in range(5):
            agg, members = bagging_predict(x_tr, y_tr, x_test, degree=8, n_models=25, lam=1e-3, seed=100 + idx)
            bag_aggs.append(agg)
            member_var_acc.append(np.mean(np.var(members, axis=0)))
        var_bag = float(np.mean(np.var(np.stack(bag_aggs), axis=0)))
        var_member = float(np.mean(member_var_acc))
        self.assertLess(var_bag, var_member)

    def test_12_invalid_inputs_fail_closed(self):
        with self.assertRaises(ValueError):
            generate_data(1)
        with self.assertRaises(ValueError):
            generate_data(True)
        with self.assertRaises(ValueError):
            generate_data(10, noise_std=-0.1)
        with self.assertRaises(ValueError):
            generate_data(10, noise_std=float("nan"))
        with self.assertRaises(ValueError):
            fit_polynomial([], [], 2)
        with self.assertRaises(ValueError):
            fit_polynomial([1.0, 2.0], [1.0], 2)
        with self.assertRaises(ValueError):
            fit_polynomial([1.0, 2.0], [1.0, 2.0], True)
        with self.assertRaises(ValueError):
            fit_polynomial([1.0, 2.0], [1.0, 2.0], 1.5)
        with self.assertRaises(ValueError):
            fit_polynomial([1.0, float("inf")], [1.0, 2.0], 1)
        with self.assertRaises(ValueError):
            fit_polynomial([2.0, 2.0], [1.0, 3.0], 1)
        with self.assertRaises(ValueError):
            bias_variance_decomposition([], n_bootstrap=5)
        with self.assertRaises(ValueError):
            bias_variance_decomposition([2], n_bootstrap=0)

    def test_13_numeric_stability_degree_15(self):
        x = np.linspace(-3.0, 3.0, 30)
        y = true_function(x)
        model = fit_polynomial(x, y, degree=15, lam=0.1)
        self.assertTrue(np.all(np.isfinite(model["w"])))
        preds = predict_polynomial(x, model)
        self.assertTrue(np.all(np.isfinite(preds)))

if __name__ == "__main__":
    unittest.main()