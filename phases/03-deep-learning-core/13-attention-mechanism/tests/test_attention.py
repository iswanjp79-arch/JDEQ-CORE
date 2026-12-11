import unittest
from code.attention import softmax, scaled_dot_product_attention

class TestAttention(unittest.TestCase):
    def test_softmax(self):
        self.assertAlmostEqual(sum(softmax([1.0, 2.0, 3.0])), 1.0)

    def test_attention(self):
        q = [1.0, 0.0]; k = [1.0, 0.0]; v = [10.0, 20.0]
        out = scaled_dot_product_attention(q, k, v)
        self.assertEqual(len(out), 2)

if __name__ == '__main__':
    unittest.main()
