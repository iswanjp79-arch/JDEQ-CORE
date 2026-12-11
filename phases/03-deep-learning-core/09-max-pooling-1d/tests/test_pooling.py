import unittest
from code.pooling import max_pool1d

class TestPooling(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(max_pool1d([1.0, 3.0, 2.0, 4.0], 2), [3.0, 4.0])

    def test_stride(self):
        self.assertEqual(max_pool1d([1.0, 3.0, 2.0, 4.0, 5.0], 2, 1), [3.0, 3.0, 4.0, 5.0])

if __name__ == '__main__':
    unittest.main()
