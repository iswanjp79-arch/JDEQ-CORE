import unittest, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import recovery_engine as e
class T(unittest.TestCase):
    def test_zs_flat(self): self.assertEqual(e.z_score([1]*5),[False]*5)
    def test_zs_out(self): self.assertTrue(e.z_score([1,1,1,1,1,1,1,1,1,1,100],3.0)[-1])
    def test_iqr_out(self): self.assertTrue(e.iqr_flags([1,2,3,4,5,6,7,100],1.5)[-1])
    def test_if_sep(self):
        import random; rng=random.Random(1)
        X=[[rng.gauss(0,1),rng.gauss(0,1)] for _ in range(200)]
        m=e.IForest(n=50,m=64).fit(X)
        avg=sum(m.score(x) for x in X)/len(X)
        self.assertGreater(m.score([10,10]),avg)
    def test_ens_range(self):
        for v in e.ensemble([[1,2,3],[100,200,300]]):
            self.assertGreaterEqual(v,0.0); self.assertLessEqual(v,1.0)
    def test_patk(self): self.assertAlmostEqual(e.precision_at_k([.9,.8,.1,.05],[1,0,1,0],2),0.5)
    def test_auprc(self): self.assertGreater(e.auprc([.9,.8,.1],[1,1,0]),0.8)
if __name__=='__main__': unittest.main()
