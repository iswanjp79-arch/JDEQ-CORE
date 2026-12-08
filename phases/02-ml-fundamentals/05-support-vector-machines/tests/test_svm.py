import unittest
import math
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from svm import *

class TestSVM(unittest.TestCase):
    def test_kernels(self):
        x1 = [1, 2]
        x2 = [3, 4]
        self.assertEqual(linear_kernel(x1, x2), 11)
        self.assertEqual(polynomial_kernel(x1, x2, degree=2, coef0=1), 144)
        self.assertAlmostEqual(rbf_kernel(x1, x2, gamma=0.5), math.exp(-4), places=5)
        
        k_mat = kernel_matrix([x1], [x2], linear_kernel)
        self.assertEqual(k_mat, [[11]])
        
        with self.assertRaises(ValueError):
            kernel_matrix([[1]]*501, [[1]]*501, linear_kernel)

    def test_convert_labels(self):
        self.assertEqual(convert_labels([0, 1, 0]), [-1, 1, -1])
        self.assertEqual(convert_labels([-1, 1, 1], source='pm1', target='01'), [0, 1, 1])
        with self.assertRaises(ValueError):
            convert_labels([2, 3])

    def test_losses(self):
        y_true = [1, -1, 1]
        y_pred = [1.0, -0.5, -1.0]
        self.assertAlmostEqual(hinge_loss(y_true, y_pred), (0 + 0.5 + 2) / 3, places=5)
        self.assertGreater(logistic_loss(y_true, y_pred), 0)
        
        svr = LinearSVR(epsilon=0.1)
        # |1 - 1.0| = 0 -> 0
        # |-1 - (-0.5)| = 0.5 -> 0.4
        # |1 - (-1.0)| = 2.0 -> 1.9
        self.assertAlmostEqual(svr.epsilon_loss(y_true, y_pred), (0 + 0.4 + 1.9) / 3, places=5)

    def test_margin_sv(self):
        self.assertAlmostEqual(margin_width([3, 4]), 2.0 / 5.0, places=5)
        with self.assertRaises(ValueError):
            margin_width([0, 0])
        
        X = [[1, 1], [2, 2], [3, 3]]
        y = [1, 1, -1]
        w = [1.0, 1.0]
        b = -1.0
        sv = find_support_vectors(X, y, w, b, tol=0.1)
        self.assertIn(0, sv)
        self.assertNotIn(1, sv)

    def test_svm(self):
        X = [[1, 2], [2, 3], [3, 3], [-1, -2], [-2, -3], [-3, -3]]
        y = [1, 1, 1, -1, -1, -1]
        model = LinearSVM(learning_rate=0.001, n_iters=1000)
        model.fit(X, y)
        preds = model.predict(X)
        self.assertEqual(preds, y)
        self.assertGreater(len(model.loss_history), 0)
        
        dec = model.decision_function(X)
        self.assertEqual(len(dec), len(X))

    def test_svr(self):
        X = [[1], [2], [3], [4], [5]]
        y = [2, 4, 6, 8, 10]
        model = LinearSVR(learning_rate=0.001, n_iters=1000, epsilon=0.1)
        model.fit(X, y)
        preds = model.predict(X)
        for p, t in zip(preds, y):
            self.assertAlmostEqual(p, t, delta=0.5)
        self.assertGreater(len(model.loss_history), 0)

    def test_errors(self):
        with self.assertRaises(ValueError): LinearSVM().fit([], [])
        with self.assertRaises(ValueError): LinearSVM().fit([[1]], [0])
        with self.assertRaises(ValueError): LinearSVM().fit([[float('nan')]], [1])
        with self.assertRaises(ValueError): LinearSVM().fit([[1, 2], [3]], [1, -1])
        with self.assertRaises(ValueError): LinearSVR().fit([], [])
        with self.assertRaises(ValueError): LinearSVR(epsilon=0)
        with self.assertRaises(ValueError): LinearSVR().predict([[1]])
        with self.assertRaises(ValueError): LinearSVM().predict([[1]])
        
        # Fit valid, predict invalid
        m = LinearSVM().fit([[1, 2]], [1])
        with self.assertRaises(ValueError): m.predict([[1, 2, 3]])

if __name__ == '__main__':
    unittest.main()