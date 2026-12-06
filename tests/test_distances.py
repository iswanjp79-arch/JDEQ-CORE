import unittest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../phases/01-math-foundations/14-norms-and-distances/code')))
from distances import *

class TestDistances(unittest.TestCase):
    def test_l1_norm(self):
        self.assertAlmostEqual(l1_norm([1, -2, 3]), 6.0, places=9)
    def test_l2_norm(self):
        self.assertAlmostEqual(l2_norm([3, 4]), 5.0, places=9)
    def test_lp_norm(self):
        self.assertAlmostEqual(lp_norm([1, 2, 3], 3), (1+8+27)**(1/3), places=9)
    def test_linf_norm(self):
        self.assertAlmostEqual(linf_norm([1, -5, 3]), 5.0, places=9)
    def test_l1_distance(self):
        self.assertAlmostEqual(l1_distance([1, 2], [4, 6]), 7.0, places=9)
    def test_l2_distance(self):
        self.assertAlmostEqual(l2_distance([1, 2], [4, 6]), 5.0, places=9)
    def test_linf_distance(self):
        self.assertAlmostEqual(linf_distance([1, 2], [4, 6]), 4.0, places=9)
    def test_cosine_similarity(self):
        self.assertAlmostEqual(cosine_similarity([1, 0], [0, 1]), 0.0, places=9)
    def test_cosine_distance(self):
        self.assertAlmostEqual(cosine_distance([1, 0], [1, 0]), 0.0, places=9)
    def test_dot_product(self):
        self.assertAlmostEqual(dot_product([1, 2, 3], [4, 5, 6]), 32.0, places=9)
    def test_mahalanobis_distance(self):
        cov = [[1, 0], [0, 100]]
        self.assertAlmostEqual(mahalanobis_distance([14, 10], [10, 10], cov), 4.0, places=9)
    def test_jaccard_similarity(self):
        self.assertAlmostEqual(jaccard_similarity([1, 2, 3], [2, 3, 4]), 2/4, places=9)
    def test_jaccard_distance(self):
        self.assertAlmostEqual(jaccard_distance([1, 2, 3], [2, 3, 4]), 0.5, places=9)
    def test_edit_distance(self):
        self.assertAlmostEqual(edit_distance("kitten", "sitting"), 3.0, places=9)
    def test_kl_divergence(self):
        self.assertAlmostEqual(kl_divergence([0.5, 0.5], [0.5, 0.5]), 0.0, places=9)
    def test_wasserstein_1d(self):
        self.assertAlmostEqual(wasserstein_1d([1, 2], [3, 4]), 2.0, places=9)
    def test_find_nearest_neighbor(self):
        self.assertEqual(find_nearest_neighbor([0, 0], [[1, 1], [2, 2]], l2_distance), 0)
    def test_embedding_similarity_search(self):
        self.assertEqual(embedding_similarity_search([0, 0], [[1, 1], [0.1, 0.1]], l2_distance, 1), [1])
    def test_nearest_neighbor_disagreement_demo(self):
        self.assertEqual(nearest_neighbor_disagreement_demo(), [0, 1, 2, 3])
    def test_consistency_checks(self):
        x = [1, 2, 3]
        y = [4, 5, 6]
        self.assertAlmostEqual(l1_norm(x) + l1_norm(y), l1_distance(x, y) + 2 * l1_norm([min(a, b) for a, b in zip(x, y)]), places=9)

if __name__ == '__main__':
    unittest.main()
