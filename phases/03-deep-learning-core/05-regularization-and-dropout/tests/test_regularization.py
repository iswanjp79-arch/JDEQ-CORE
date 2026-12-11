import unittest
from code.regularization import l2_penalty, apply_dropout

class TestRegularization(unittest.TestCase):
    def test_l2_penalty(self):
        self.assertAlmostEqual(l2_penalty([1.0, 2.0], 0.1), 0.5)

    def test_dropout(self):
        self.assertEqual(apply_dropout([1.0, 2.0, 3.0], [0, 1, 0]), [0.0, 2.0, 0.0])

if __name__ == '__main__':
    unittest.main()
