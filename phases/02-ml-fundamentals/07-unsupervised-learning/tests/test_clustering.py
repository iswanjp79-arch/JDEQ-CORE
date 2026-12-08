import unittest
import math
import random
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from clustering import *

class TestUnsupervised(unittest.TestCase):
    def test_euclidean(self):
        self.assertAlmostEqual(euclidean_distance([0, 0], [3, 4]), 5.0)
        with self.assertRaises(ValueError): euclidean_distance([1], [1, 2])

    def test_kmeans(self):
        data = [[1, 1], [1.1, 1.1], [10, 10], [10.1, 10.1]]
        assigns, cents = kmeans(data, 2, seed=42)
        self.assertEqual(len(assigns), 4)
        self.assertEqual(len(cents), 2)
        self.assertEqual(assigns, kmeans(data, 2, seed=42)[0])

    def test_inertia_silhouette(self):
        data = [[1, 1], [1.1, 1.1], [10, 10], [10.1, 10.1]]
        assigns = [0, 0, 1, 1]
        cents = [[1.05, 1.05], [10.05, 10.05]]
        self.assertTrue(compute_inertia(data, assigns, cents) > 0)
        self.assertAlmostEqual(silhouette_score(data, assigns), 0.99, places=1)

    def test_dbscan(self):
        data = [[1, 1], [1.1, 1.1], [10, 10], [20, 20]]
        labels = dbscan(data, eps=1.5, min_samples=2)
        self.assertEqual(labels[0], 0)
        self.assertEqual(labels[2], -1)
        self.assertEqual(labels[3], -1)

    def test_gmm(self):
        data = [[1, 1], [1.1, 1.1], [10, 10], [10.1, 10.1]]
        assigns, means, weights, resp = gmm(data, 2, seed=42)
        self.assertEqual(len(assigns), 4)
        self.assertEqual(len(resp), 4)

    def test_generators_and_anomalies(self):
        data, _ = make_blobs([[1, 1], [10, 10]], 10, seed=42)
        self.assertEqual(len(data), 20)
        
        m_data, _ = make_moons(101, seed=42)
        self.assertEqual(len(m_data), 101)
        
        anom = detect_anomalies(data, eps=1.5, min_samples=2, gmm_k=2, seed=42)
        self.assertIn("consensus_anomalies", anom)

    def test_random_state_isolation(self):
        state = random.getstate()
        kmeans([[1], [2]], 2)
        dbscan([[1], [2]], 1, 1)
        gmm([[1], [2]], 2)
        make_blobs([[1]], 1)
        make_moons(10)
        detect_anomalies([[1], [2], [10], [11]], gmm_k=2)
        self.assertEqual(random.getstate(), state)

    def test_errors(self):
        with self.assertRaises(ValueError): kmeans([], 2)
        with self.assertRaises(ValueError): kmeans([[1, 2]], 0)
        with self.assertRaises(ValueError): dbscan([[1]], 0, 1)
        with self.assertRaises(ValueError): gmm([[1]], 2)
        with self.assertRaises(ValueError): make_moons(1)
        with self.assertRaises(ValueError): make_blobs([])
        with self.assertRaises(ValueError): make_blobs([[1, 2]], n_per_cluster=0)
        with self.assertRaises(ValueError): make_blobs([[1, 2]], spread=-1)

if __name__ == '__main__':
    unittest.main()