import unittest
import math
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from knn import *

class TestDistanceMetrics(unittest.TestCase):
    def test_l1(self):
        self.assertEqual(l1_distance([1, 2], [3, 4]), 4)
    def test_l2(self):
        self.assertEqual(l2_distance([0, 0], [3, 4]), 5)
    def test_cosine(self):
        self.assertAlmostEqual(cosine_distance([1, 0], [0, 1]), 1.0)
        self.assertAlmostEqual(cosine_distance([1, 2], [2, 4]), 0.0)
        self.assertEqual(cosine_distance([0, 0], [1, 2]), 1.0)
    def test_minkowski(self):
        self.assertEqual(minkowski_distance([1, 2], [3, 4], p=1), 4)
        self.assertEqual(minkowski_distance([0, 0], [3, 4], p=2), 5)
        self.assertEqual(minkowski_distance([1, 5], [3, 1], p=float('inf')), 4)
        with self.assertRaises(ValueError): minkowski_distance([1], [2], p=0)

class TestStandardize(unittest.TestCase):
    def test_standardize(self):
        X = [[1, 2], [3, 4], [5, 6]]
        Xs, m, s = standardize(X)
        self.assertEqual(m, [3.0, 4.0])
        self.assertAlmostEqual(s[0], math.sqrt(8/3))
        Xs2, _, _ = standardize([[7, 8]], m, s)
        self.assertEqual(Xs2, [[4.0 / s[0], 4.0 / s[1]]])

class TestKNNClassification(unittest.TestCase):
    def test_basic(self):
        X = [[0], [1], [2], [3]]
        y = ['a', 'a', 'b', 'b']
        knn = KNN(k=1)
        knn.fit(X, y)
        self.assertEqual(knn.predict([[0.4]]), ['a'])
        self.assertEqual(knn.predict([[2.5]]), ['b'])
    def test_weighted(self):
        X = [[0], [1], [2]]
        y = ['a', 'a', 'b']
        knn = KNN(k=3, weighted=True)
        knn.fit(X, y)
        self.assertEqual(knn.predict([[0.1]]), ['a'])

class TestKNNRegression(unittest.TestCase):
    def test_basic(self):
        X = [[0], [1], [2]]
        y = [0, 10, 20]
        knn = KNN(k=2, task='regression')
        knn.fit(X, y)
        self.assertEqual(knn.predict([[0.5]]), [5.0])

class TestKDTree(unittest.TestCase):
    def test_kdtree(self):
        X = [[1, 1], [2, 2], [3, 3], [4, 4]]
        tree = KDTree(X)
        dist, idx = tree.query([0, 0], k=1)[0]
        self.assertEqual(idx, 0)
        self.assertAlmostEqual(dist, math.sqrt(2))
        
        X_dup = [[1, 1], [1, 1], [2, 2]]
        tree_dup = KDTree(X_dup)
        res = tree_dup.query([1, 1], k=2)
        self.assertEqual(len(res), 2)
        self.assertEqual(res[0][1], 0)
        self.assertEqual(res[1][1], 1)

class TestDiagnostics(unittest.TestCase):
    def test_curse(self):
        res = curse_of_dimensionality_ratio(dims=(2, 10), n_points=10)
        self.assertIn(2, res)
        self.assertIn(10, res)
    def test_benchmark(self):
        res = benchmark_kdtree_vs_bruteforce(n_points=50, dims=2, n_queries=5, k=2)
        self.assertIn('speedup', res)

class TestInputValidation(unittest.TestCase):
    def test_errors(self):
        with self.assertRaises(ValueError): KNN(k=0)
        with self.assertRaises(ValueError): KNN(k=2.5)
        with self.assertRaises(ValueError): KNN(task='invalid')
        with self.assertRaises(ValueError): KNN(distance_fn="not_callable")
        
        knn = KNN(k=1)
        with self.assertRaises(ValueError): knn.fit([], [])
        with self.assertRaises(ValueError): knn.fit([[1]], [])
        with self.assertRaises(ValueError): knn.fit([[1, 2], [3]], [1, 2])
        
        # FIX: Mengubah [[1], [2]] menjadi [[1, 2]] untuk memicu feature mismatch
        with self.assertRaises(ValueError): knn.fit([[1]], [1]).predict([[1, 2]])
        
        with self.assertRaises(ValueError): KNN(k=5).fit([[1]], [1]).predict([[1]])
        
        with self.assertRaises(ValueError): standardize([[1, float('nan')]])
        with self.assertRaises(ValueError): standardize([[1]], means=[0, 1], stds=[1, 1])
        with self.assertRaises(ValueError): standardize([[1]], means=[0], stds=[0])
        
        with self.assertRaises(ValueError): l2_distance([1], [1, 2])
        with self.assertRaises(ValueError): KDTree([])

class TestDeterminism(unittest.TestCase):
    def test_tie_break(self):
        X = [[1], [2], [3], [4]]
        y = ['a', 'b', 'b', 'a']
        knn = KNN(k=2)
        knn.fit(X, y)
        self.assertEqual(knn.predict([[0]]), ['a'])

if __name__ == '__main__':
    unittest.main()