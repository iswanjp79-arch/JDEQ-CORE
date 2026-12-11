import unittest
from code.retraining import should_retrain

class TestRetraining(unittest.TestCase):
    def test_no_retrain(self):
        self.assertFalse(should_retrain(0.1, 0.2, 0.0))

    def test_drift_retrain(self):
        self.assertTrue(should_retrain(0.3, 0.2, 0.0))

    def test_performance_retrain(self):
        self.assertTrue(should_retrain(0.1, 0.2, 0.06))

if __name__ == '__main__':
    unittest.main()
