import unittest
from code.init import he_initialization, xavier_initialization, create_batches

class TestInit(unittest.TestCase):
    def test_batching(self):
        self.assertEqual(create_batches([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]])

    def test_shapes(self):
        self.assertEqual(len(he_initialization(10)), 10)
        self.assertEqual(len(xavier_initialization(4, 5)), 20)

if __name__ == '__main__':
    unittest.main()
