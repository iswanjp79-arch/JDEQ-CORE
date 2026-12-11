import unittest
from code.dense import flatten, DenseLayer

class TestL10(unittest.TestCase):
    def test_flatten(self):
        self.assertEqual(flatten([[1.0, 2.0], [3.0, 4.0]]), [1.0, 2.0, 3.0, 4.0])

    def test_dense(self):
        layer = DenseLayer([[1.0, 2.0], [3.0, 4.0]], [0.5, -0.5])
        self.assertEqual(layer.forward([1.0, 1.0]), [3.5, 6.5])

if __name__ == '__main__':
    unittest.main()
