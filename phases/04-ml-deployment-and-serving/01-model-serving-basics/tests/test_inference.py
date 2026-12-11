import unittest
from code.inference import linear_predict

class TestInference(unittest.TestCase):
    def test_linear_predict(self):
        self.assertEqual(linear_predict([1.0, 2.0], 0.5, [2.0, 3.0]), 8.5)
        with self.assertRaises(ValueError):
            linear_predict([1.0], 0.0, [1.0, 2.0])

if __name__ == '__main__':
    unittest.main()
