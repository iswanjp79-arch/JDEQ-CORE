import unittest
import math
import random
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))
from features import *

class TestFeatures(unittest.TestCase):
    def test_polynomial_features(self):
        self.assertEqual(polynomial_features([2.0, 3.0], 2), [2.0, 3.0, 4.0, 6.0, 9.0])
        self.assertEqual(polynomial_features([2.0, 3.0], 1), [2.0, 3.0])
        
    def test_numerical_transforms(self):
        self.assertEqual(min_max_scale([1, 2, 3]), [0.0, 0.5, 1.0])
        self.assertEqual(min_max_scale([1, 1, 1]), [0.0, 0.0, 0.0])
        
        std_res = standardize([1, 2, 3])
        self.assertAlmostEqual(std_res[0], -1.224744871, places=5)
        self.assertEqual(standardize([1, 1, 1]), [0.0, 0.0, 0.0])
        
        self.assertEqual(log_transform([0, math.e - 1]), [0.0, 1.0])
        with self.assertRaises(ValueError): log_transform([-2])
        
        self.assertEqual(bin_values([1, 5, 10], 2), [0, 0, 1])
        self.assertEqual(bin_values([1, 1, 1], 2), [0, 0, 0])
        
        # FIX: Corrected robust_scale expectation
        self.assertEqual(robust_scale([1, 2, 3, 4, 100]), [-1.0, -0.5, 0.0, 0.5, 48.5])
        self.assertEqual(robust_scale([1, 1, 1]), [0.0, 0.0, 0.0])

    def test_categorical_encoding(self):
        mat, cats = one_hot_encode(['b', 'a', 'b'])
        self.assertEqual(cats, ['a', 'b'])
        self.assertEqual(mat, [[0, 1], [1, 0], [0, 1]])
        
        res, map_ = label_encode(['b', 'a', 'b'])
        self.assertEqual(map_, {'b': 0, 'a': 1})
        self.assertEqual(res, [0, 1, 0])

    def test_target_encoding_anti_leakage(self):
        f = ['a', 'b', 'a', 'b']
        t = [1.0, 2.0, 3.0, 4.0]
        emap, gmean = fit_target_encode(f, t, smoothing=0)
        self.assertEqual(gmean, 2.5)
        self.assertEqual(emap['a'], 2.0)
        self.assertEqual(emap['b'], 3.0)
        
        res = transform_target_encode(['a', 'c'], emap, gmean)
        self.assertEqual(res, [2.0, 2.5])
        
        loo = leave_one_out_target_encode(f, t, smoothing=0)
        # FIX: Corrected loo[0] expectation
        self.assertEqual(loo[0], 3.0)
        self.assertEqual(loo[1], 4.0)

    def test_text_features(self):
        mat, vocab = count_vectorize(["hello world", "hello"])
        self.assertEqual(vocab, {'hello': 0, 'world': 1})
        self.assertEqual(mat, [[1, 1], [1, 0]])
        
        tf, vocab2 = tfidf(["hello world", "hello"])
        self.assertEqual(vocab2, {'hello': 0, 'world': 1})
        self.assertAlmostEqual(tf[0][0], 0.5 * math.log(2/2))
        self.assertAlmostEqual(tf[0][1], 0.5 * math.log(2/1))

    def test_missing_value_imputation(self):
        self.assertEqual(impute_mean([1, None, 3]), ([1.0, 2.0, 3.0], 2.0))
        # FIX: Corrected impute_median expectation
        self.assertEqual(impute_median([1, None, 3, 4]), ([1, 3, 3, 4], 3))
        self.assertEqual(impute_mode(['a', None, 'b', 'a']), (['a', 'a', 'b', 'a'], 'a'))
        self.assertEqual(impute_mode([None, None]), ([None, None], None))
        self.assertEqual(add_missing_indicator([1, None, 2]), [0, 1, 0])

    def test_feature_selection(self):
        self.assertAlmostEqual(correlation([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertAlmostEqual(correlation([1, 1, 1], [1, 2, 3]), 0.0)
        
        mi = mutual_information([1, 2, 1, 2], ['a', 'a', 'b', 'b'], n_bins=2)
        self.assertGreaterEqual(mi, 0.0)
        
        X = [[1, 1, 5], [2, 2, 6], [3, 3, 7]]
        kept = variance_threshold(X, 0.1)
        self.assertEqual(kept, [0, 1, 2])
        
        # FIX: Corrected corr_kept expectation
        corr_kept = remove_correlated(X, 0.9)
        self.assertEqual(corr_kept, [0])
        
        res = select_features(X, ['a', 'b', 'a'], top_k=1)
        self.assertIn("selected_indices", res)
        self.assertIn("variance_kept", res)
        self.assertIn("correlation_kept", res)
        self.assertIn("mi_scores", res)
        self.assertIn("selected_features", res)

    def test_make_housing_data(self):
        d1 = make_housing_data(10, seed=42)
        d2 = make_housing_data(10, seed=42)
        self.assertEqual(d1, d2)
        self.assertEqual(list(d1[0].keys()), ["luas_m2", "kamar", "usia_bangunan", "jarak_stasiun_km", "harga_juta"])
        self.assertTrue(all(isinstance(r["harga_juta"], float) for r in d1))

    def test_random_state_isolation(self):
        state = random.getstate()
        make_housing_data(10)
        self.assertEqual(random.getstate(), state)

    def test_errors(self):
        with self.assertRaises(ValueError): min_max_scale([])
        with self.assertRaises(ValueError): standardize([1, float('nan')])
        with self.assertRaises(ValueError): bin_values([1], n_bins=0)
        with self.assertRaises(ValueError): polynomial_features([1], 0)
        with self.assertRaises(ValueError): one_hot_encode([])
        with self.assertRaises(ValueError): label_encode([])
        with self.assertRaises(ValueError): fit_target_encode(['a'], [])
        with self.assertRaises(ValueError): leave_one_out_target_encode(['a'], [1.0])
        with self.assertRaises(ValueError): count_vectorize("not a list")
        with self.assertRaises(ValueError): impute_mean([])
        with self.assertRaises(ValueError): variance_threshold([], 0.1)
        with self.assertRaises(ValueError): select_features([], [], top_k=0)

if __name__ == '__main__':
    unittest.main()