import unittest
from code.drift import detect_mean_shift

class TestDrift(unittest.TestCase):
    def test_no_drift(self):
        self.assertFalse(detect_mean_shift(10.0, 10.05, 0.1))

    def test_drift(self):
        self.assertTrue(detect_mean_shift(10.0, 10.5, 0.1))

if __name__ == '__main__':
    unittest.main()
