import unittest, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import imbalanced as e

class TestImbalanced(unittest.TestCase):
    def test_id_ut_001(self):
        y_true = [0]*999 + [1]; y_pred = [0]*1000
        self.assertEqual(e.recall(y_true, y_pred), 0.0)
        self.assertEqual(e.f1_score(y_true, y_pred), 0.0)
        self.assertEqual(e.mcc(y_true, y_pred), 0.0)

    def test_id_ut_002(self):
        y_true = [1, 0, 1, 0]; y_pred = [1, 0, 0, 1]
        self.assertEqual(e.confusion_matrix_values(y_true, y_pred), (1, 1, 1, 1))

    def test_id_ut_003(self):
        y_true = [1, 1]; y_pred = [1, 1]
        self.assertEqual(e.precision(y_true, y_pred), 1.0)
        self.assertEqual(e.recall(y_true, y_pred), 1.0)
        self.assertEqual(e.f1_score(y_true, y_pred), 1.0)
        self.assertEqual(e.mcc(y_true, y_pred), 0.0)

    def test_id_ut_004(self):
        self.assertAlmostEqual(e.fbeta_score([1,1,0,0],[1,1,1,1], beta=2.0), 0.8333333333333334)

    def test_id_ut_005(self):
        self.assertAlmostEqual(e.mcc([1,1,0,0],[1,1,0,0]), 1.0)

    def test_id_ut_006(self):
        self.assertAlmostEqual(e.auprc([1,1,0],[0.9,0.8,0.1]), 1.0)

    def test_id_ut_007(self):
        self.assertGreater(e.auprc([1,0,1],[0.5,0.5,0.5]), 0.0)

    def test_id_ut_008(self):
        with self.assertRaises(ValueError): e.auprc([1,1], [0.9,0.8])

    def test_id_ut_009(self):
        X, y = e.make_imbalanced_data(80, 20)
        self.assertEqual(len(y), 100)
        self.assertEqual(sum(y), 20)

    def test_id_ut_010(self):
        X1, y1 = e.make_imbalanced_data(10, 5, seed=1)
        X2, y2 = e.make_imbalanced_data(10, 5, seed=1)
        self.assertEqual(X1, X2)

    def test_id_ut_011(self):
        with self.assertRaises(ValueError): e.confusion_matrix_values([1], [1, 0])

    def test_id_ut_012(self):
        X, y = e.random_oversample([[1]], [1], target_ratio=1.0)
        self.assertEqual(len(y), 1) # Fallback if no majority

    def test_id_ut_013(self):
        X, y = e.random_undersample([[1],[2],[3]], [0,0,1], target_ratio=1.0)
        self.assertEqual(sum(1 for v in y if v==0), 1)

    def test_id_ut_014(self):
        synth = e.smote([[0,0],[1,1]], k=1, n_synthetic=10)
        for s in synth: self.assertTrue(0 <= s[0] <= 1 and 0 <= s[1] <= 1)

    def test_id_ut_015(self):
        s1 = e.smote([[0,0],[1,1]], k=1, n_synthetic=5, seed=42)
        s2 = e.smote([[0,0],[1,1]], k=1, n_synthetic=5, seed=42)
        self.assertEqual(s1, s2)

    def test_id_ut_016(self):
        with self.assertRaises(ValueError): e.smote([[1,1]], k=5)

    def test_id_ut_017(self):
        w = e.compute_class_weights([0,0,0,1])
        self.assertAlmostEqual(w[1], 2.0)

    def test_id_ut_018(self):
        m = e.logistic_regression_weighted([[1,1],[0,0]],[1,0],{1:1.0,0:1.0},epochs=10)
        self.assertTrue(all(math.isfinite(x) for x in m["weights"]))

    def test_id_ut_019(self):
        with self.assertRaises(ValueError): e.predict_proba([[1]], {"weights":[1,2],"bias":0})

    def test_id_ut_020(self):
        self.assertAlmostEqual(e.bayes_cost_threshold(1.0, 20.0), 1.0/21.0)

    def test_id_ut_021(self):
        th = e.find_optimal_threshold([1,0,1,0],[0.9,0.1,0.8,0.2], metric="f1")
        self.assertTrue(0.0 <= th <= 1.0)

    def test_id_ut_022(self):
        th = e.find_optimal_threshold([1,0],[0.5,0.5], metric="f1")
        self.assertEqual(th, 0.5)

    def test_id_ut_023(self):
        tr, va, te = e.stratified_split_indices([0,0,0,0,1,1,1,1])
        self.assertEqual(len(set(tr+va+te)), 8)

    def test_id_ut_024(self):
        tr, va, te = e.stratified_split_indices([0,0,0,0,1,1,1,1])
        self.assertEqual(len(set(tr).intersection(va)), 0)

    def test_id_ut_025(self):
        self.assertIsInstance(e.check_optional_oracles(), dict)

if __name__ == '__main__':
    unittest.main()