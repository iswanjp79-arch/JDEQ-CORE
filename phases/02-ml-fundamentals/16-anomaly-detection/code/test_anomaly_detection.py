import unittest, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import anomaly_detection as e

class TestAnomalyDetection(unittest.TestCase):
    # 1-5: Z-Score
    def test_zs_1_flat(self): self.assertEqual(e.z_score([1]*5),[False]*5)
    def test_zs_2_outlier(self): self.assertTrue(e.z_score([1,1,1,1,1,1,1,1,1,1,100],3.0)[-1])
    def test_zs_3_no_outlier(self): self.assertFalse(e.z_score([1,2,3,4,5],3.0)[-1])
    def test_zs_4_empty(self): self.assertEqual(e.z_score([],3.0),[])
    def test_zs_5_single(self): self.assertEqual(e.z_score([1],3.0),[False])

    # 6-10: IQR
    def test_iqr_1_outlier(self): self.assertTrue(e.iqr_flags([1,2,3,4,5,6,7,100],1.5)[-1])
    def test_iqr_2_no_outlier(self): self.assertFalse(e.iqr_flags([1,2,3,4,5,6,7,8],1.5)[-1])
    def test_iqr_3_empty(self): self.assertEqual(e.iqr_flags([],1.5),[])
    def test_iqr_4_factor(self): self.assertTrue(e.iqr_flags([1,2,3,4,5,6,7,20],1.5)[-1])
    def test_iqr_5_flat(self): self.assertEqual(e.iqr_flags([1,1,1,1],1.5),[False]*4)

    # 11-15: Isolation Forest
    def test_if_1_sep(self):
        import random; rng=random.Random(1)
        X=[[rng.gauss(0,1),rng.gauss(0,1)] for _ in range(100)]
        m=e.IForest(n=20,m=32).fit(X)
        avg=sum(m.score(x) for x in X)/len(X)
        self.assertGreater(m.score([10,10]),avg)
    def test_if_2_empty(self): self.assertEqual(e.IForest().score([1,2]),0.5)
    def test_if_3_fit(self): 
        m=e.IForest(n=10,m=10).fit([[1,2],[3,4],[5,6]]); self.assertIsNotNone(m)
    def test_if_4_same(self): 
        m=e.IForest(n=10).fit([[1,1],[1,1]]); self.assertEqual(m.score([1,1]),0.5)
    def test_if_5_range(self):
        m=e.IForest(n=10).fit([[i,i] for i in range(10)])
        self.assertTrue(0.0 <= m.score([5,5]) <= 1.0)

    # 16-20: LOF
    def test_lof_1_single(self): self.assertEqual(e.lof([[1,2]]), [1.0])
    def test_lof_2_flat(self): self.assertEqual(e.lof([[1,1],[1,1],[1,1]]), [1.0, 1.0, 1.0])
    def test_lof_3_outlier(self):
        X = [[1,1]]*5 + [[10,10]]
        res = e.lof(X, k=2)
        self.assertGreater(res[-1], 1.0)
    def test_lof_4_empty(self): self.assertEqual(e.lof([]), [])
    def test_lof_5_normal(self):
        X = [[1,1],[2,2],[1.5,1.5]]
        res = e.lof(X, k=1)
        self.assertEqual(len(res), 3)

    # 21-25: Metrics & Ensemble
    def test_ens_1_range(self):
        for v in e.ensemble([[1,2,3],[100,200,300]]): self.assertTrue(0.0 <= v <= 1.0)
    def test_ens_2_empty(self): self.assertEqual(e.ensemble([]), [])
    def test_patk_1(self): self.assertAlmostEqual(e.precision_at_k([.9,.8,.1,.05],[1,0,1,0],2),0.5)
    def test_patk_2_empty(self): self.assertEqual(e.precision_at_k([],[],1),0.0)
    def test_auprc_1(self): self.assertGreater(e.auprc([.9,.8,.1],[1,1,0]),0.8)

if __name__ == '__main__':
    unittest.main()