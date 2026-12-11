import unittest
from code.drift_eval import psi_score

class TestDriftEval(unittest.TestCase):
    def test_zero_drift(self):
        self.assertEqual(psi_score([0.5, 0.5], [0.5, 0.5]), 0.0)
    def test_positive_drift(self):
        self.assertGreater(psi_score([0.8, 0.2], [0.3, 0.7]), 0.1)

if __name__ == '__main__':
    unittest.main()
