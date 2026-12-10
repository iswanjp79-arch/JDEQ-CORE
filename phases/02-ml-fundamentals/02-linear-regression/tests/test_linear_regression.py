import unittest
import numpy as np
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from linear_regression import *

class TestP02L02(unittest.TestCase):
    def test_gd(self):
        rng = np.random.default_rng(42)
        X = rng.uniform(0, 10, 100)
        y = 3.0 * X + 7.0 + rng.normal(0, 2, 100)
        model = LinearRegression(lr=0.01, epochs=2000)
        model.fit(X, y)
        self.assertAlmostEqual(model.w, 3.0, delta=0.5)
        self.assertAlmostEqual(model.b, 7.0, delta=0.5)
        self.assertTrue(all(model.cost_history[i] >= model.cost_history[i+1] for i in range(len(model.cost_history)-1)))

    def test_normal(self):
        X = np.array([1, 2, 3, 4, 5], dtype=float)
        y = 2 * X + 1
        model = LinearRegressionNormal()
        model.fit(X, y)
        self.assertAlmostEqual(model.w, 2.0, places=5)

    def test_multiple(self):
        X = np.array([[1000, 3, 10], [1500, 4, 5], [2000, 5, 2], [2500, 3, 8], [3000, 4, 1]], dtype=float)
        y = 50*X[:,0] + 10000*X[:,1] - 1000*X[:,2] + 50000
        model = MultipleLinearRegression()
        model.fit(X, y)
        w, b = model.get_original_params()
        self.assertAlmostEqual(w[0], 50, delta=5)
        self.assertAlmostEqual(w[1], 10000, delta=1000)
        self.assertAlmostEqual(w[2], -1000, delta=500)
        self.assertAlmostEqual(b, 50000, delta=5000)

    def test_polynomial(self):
        X = np.array([-2, -1, 0, 1, 2], dtype=float)
        y = X**2
        model = PolynomialRegression(degree=2, lr=0.1, epochs=2000)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertTrue(np.allclose(preds, y, atol=0.5))

    def test_ridge(self):
        X = np.array([1, 2, 3], dtype=float)
        y = np.array([2, 4, 6], dtype=float)
        model = RidgeRegression(alpha=10.0, lr=0.01, epochs=100)
        model.fit(X, y)
        self.assertLess(abs(model.w), 2.0)

    def test_errors(self):
        with self.assertRaises(ValueError): LinearRegression().fit([], [])
        with self.assertRaises(ValueError): LinearRegression().fit([1,2], [1])
        with self.assertRaises(ValueError): LinearRegression().fit([np.nan, 2], [1, 2])
        with self.assertRaises(ValueError): LinearRegression(lr=-1)
        with self.assertRaises(ValueError): LinearRegression(epochs=0)
        with self.assertRaises(ValueError): LinearRegression().predict([1,2])
        with self.assertRaises(ValueError): LinearRegression().r_squared([1,1,1], [2,2,2])
        with self.assertRaises(ValueError): PolynomialRegression(degree=0)
        with self.assertRaises(ValueError): RidgeRegression(alpha=-1)
        with self.assertRaises(ValueError): MultipleLinearRegression().fit([1,2,3], [1,2,3])
        with self.assertRaises(ValueError): MultipleLinearRegression().fit(np.array([[],[]]), [1,2])
        with self.assertRaises(ValueError): PolynomialRegression().fit([1,2], [1])
        with self.assertRaises(ValueError): PolynomialRegression(degree=2).predict([1,2])
        with self.assertRaises(ValueError): LinearRegression(lr=100).fit([1e10], [1e20])
        with self.assertRaises(ValueError): LinearRegression().compute_cost([1,2], [1])
        with self.assertRaises(ValueError): LinearRegression().compute_gradients([1,2], [1])

if __name__ == '__main__': unittest.main()