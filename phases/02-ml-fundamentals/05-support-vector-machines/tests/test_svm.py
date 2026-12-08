import unittest
import numpy as np
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from svm import LinearSVM

class TestSVM(unittest.TestCase):
    def test_linear_separable(self):
        # Simple 2D dataset: Class 1 (top right), Class -1 (bottom left)
        X = np.array([[1, 2], [2, 3], [3, 3], [-1, -2], [-2, -3], [-3, -3]])
        y = np.array([1, 1, 1, -1, -1, -1])
        
        model = LinearSVM(learning_rate=0.001, lambda_param=0.01, n_iters=1000)
        model.fit(X, y)
        
        preds = model.predict(X)
        self.assertTrue(np.all(preds == y))

    def test_invalid_inputs(self):
        model = LinearSVM()
        with self.assertRaises(ValueError):
            model.fit([1, 2], [1, -1])  # X not 2D
        with self.assertRaises(ValueError):
            model.fit([[1], [2]], [1, 0])  # y not -1 or 1
        with self.assertRaises(ValueError):
            model.fit([[1], [2]], [1])  # Shape mismatch
        with self.assertRaises(ValueError):
            model.fit([[np.nan], [2]], [1, -1])  # Non-finite

    def test_not_fitted(self):
        model = LinearSVM()
        with self.assertRaises(ValueError):
            model.predict([[1, 2]])

if __name__ == '__main__':
    unittest.main()