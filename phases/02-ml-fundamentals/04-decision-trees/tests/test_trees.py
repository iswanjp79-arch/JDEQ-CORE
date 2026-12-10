import unittest
import random
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from trees import *

class TestTrees(unittest.TestCase):
    def test_gini(self):
        self.assertAlmostEqual(gini_impurity(['cat', 'cat', 'dog', 'dog']), 0.5)
        self.assertEqual(gini_impurity(['cat', 'cat']), 0.0)

    def test_entropy(self):
        self.assertAlmostEqual(entropy(['cat', 'cat', 'dog', 'dog']), 1.0)
        self.assertEqual(entropy(['cat', 'cat']), 0.0)

    def test_info_gain(self):
        parent = ['a', 'a', 'b', 'b']
        left = ['a', 'a']
        right = ['b', 'b']
        # FIX: Gini gain is 0.5, Entropy gain is 1.0
        self.assertAlmostEqual(information_gain(parent, left, right, criterion='gini'), 0.5)
        self.assertAlmostEqual(information_gain(parent, left, right, criterion='entropy'), 1.0)

    def test_dtree(self):
        X = [[0, 0], [0, 1], [1, 0], [1, 1]]
        y = [0, 0, 1, 1]
        dt = DecisionTree().fit(X, y)
        self.assertEqual(dt.predict([[0, 0], [1, 1]]), [0, 1])
        self.assertEqual(len(dt.feature_importances_), 2)
        self.assertAlmostEqual(sum(dt.feature_importances_), 1.0)

    def test_rf_refit(self):
        X = [[0], [1], [2], [3]]
        y = [0, 0, 1, 1]
        rf = RandomForest(n_trees=5, random_state=42)
        rf.fit(X, y)
        self.assertEqual(len(rf.trees), 5)
        rf.fit(X, y)
        self.assertEqual(len(rf.trees), 5)

    def test_random_isolation(self):
        global_state_before = random.getstate()
        rf = RandomForest(n_trees=3, random_state=99)
        rf.fit([[0],[1]], [0,1])
        self.assertEqual(random.getstate(), global_state_before)

    def test_permutation_importance(self):
        X = [[0], [1], [2], [3]]
        y = [0, 0, 1, 1]
        dt = DecisionTree().fit(X, y)
        def acc(y_true, y_pred):
            return sum(1 for a, b in zip(y_true, y_pred) if a == b) / len(y_true)
        imp = permutation_importance(dt, X, y, acc, n_repeats=2, random_state=42)
        self.assertIn('importances_mean', imp)

if __name__ == '__main__':
    unittest.main()