import unittest
import math
from code.loss import softmax, cross_entropy

class TestLoss(unittest.TestCase):
    def test_softmax(self):
        probs = softmax([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(probs), 1.0)
        self.assertAlmostEqual(probs[2], 0.6652409557748219)

    def test_cross_entropy(self):
        self.assertAlmostEqual(cross_entropy([0.1, 0.9], 1), -math.log(0.9))

if __name__ == '__main__':
    unittest.main()
