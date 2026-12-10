import unittest
import numpy as np
import sys, os

# FORCE PATH: Agar python selalu menemukan folder lessons
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from lessons.phase_02.l19_feature_engineering import FeatureEngineeringPipeline

class TestFeatureEngineering(unittest.TestCase):
    def test_happy_path(self):
        X = [[1.0, 10.0, 5.0], [4.0, 20.0, 5.1], [7.0, 30.0, 4.9]]
        sel = FeatureEngineeringPipeline(variance_threshold=1.0)
        sel.fit(X)
        _, receipt = sel.transform(X)
        self.assertEqual(receipt["binary_mask"], "110")

    def test_anti_leakage(self):
        X_train = [[10.0, 10.0], [20.0, 20.0]]
        X_test = [[30.0, 30.0]]
        sel = FeatureEngineeringPipeline()
        sel.fit(X_train)
        X_out, _ = sel.transform(X_test)
        self.assertAlmostEqual(X_out[0][0], 3.0)

    def test_nan_rejection(self):
        X_bad = [[1.0, np.nan], [2.0, 3.0]]
        sel = FeatureEngineeringPipeline()
        with self.assertRaises(ValueError):
            sel.fit(X_bad)

if __name__ == '__main__':
    unittest.main()
