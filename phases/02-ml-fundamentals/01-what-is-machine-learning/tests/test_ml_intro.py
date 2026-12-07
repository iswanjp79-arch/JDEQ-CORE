import unittest
import numpy as np
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from ml_intro import NearestCentroid, generate_synthetic_data

class TestML(unittest.TestCase):
    def test_fit_predict(self):
        X, y = generate_synthetic_data(seed=42)
        nc = NearestCentroid().fit(X, y)
        preds = nc.predict(X)
        self.assertTrue(np.mean(preds == y) > 0.9)
    def test_invalid(self):
        with self.assertRaises(ValueError): NearestCentroid().fit([1,2], [1,2])

if __name__ == '__main__': unittest.main()