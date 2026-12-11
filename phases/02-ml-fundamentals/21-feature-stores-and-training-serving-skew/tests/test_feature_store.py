import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code")))
from feature_store import FeatureDefinition, FeatureRegistry, OfflineStore, OnlineStore, detect_skew, backfill

class TestFeatureStore(unittest.TestCase):
    def setUp(self):
        self.registry = FeatureRegistry()
        self.fd = FeatureDefinition(name="purchases", entity="user", aggregate="count", window_days=30, default=0.0, version=1, ttl_days=15)
        self.registry.register(self.fd)

    def test_pit_join_ttl_and_created_guard(self):
        store = OfflineStore()
        store.add("u1", 10, 10, "purchases@1", 1.0)
        store.add("u1", 20, 25, "purchases@1", 2.0)
        
        # TTL=15
        # Label 15: Row A (event_day=10), 15-10=5 <= 15. Row B belum tercipta. → 1.0
        self.assertEqual(store.get_pit_join("u1", 15, "purchases@1", 15)["purchases@1"], 1.0)
        
        # Label 22: Row B ditolak (created_day=25 > 22). Fallback ke Row A: 22-10=12 <= 15. → 1.0
        self.assertEqual(store.get_pit_join("u1", 22, "purchases@1", 15)["purchases@1"], 1.0)
        
        # Label 26: Row B diterima (created_day=25 <= 26). 26-20=6 <= 15. → 2.0
        self.assertEqual(store.get_pit_join("u1", 26, "purchases@1", 15)["purchases@1"], 2.0)
        
        # Label 36: Row B expired (36-20=16 > 15). Row A expired (36-10=26 > 15). → None
        self.assertIsNone(store.get_pit_join("u1", 36, "purchases@1", 15))

    def test_skew_detector_multiple_samples(self):
        offline = {("u1", 1): {"f@1": 1.0}, ("u2", 1): {"f@1": 2.0}, ("u3", 1): {"f@1": 3.0}, ("u4", 1): {"f@1": 4.0}}
        online = {("u1", 1): {"f@1": 1.0}, ("u2", 1): {"f@1": 2.1}, ("u3", 1): {"f@1": 3.0}, ("u4", 1): {"f@1": 4.0}}
        res = detect_skew(offline, online, ["f@1"])
        self.assertEqual(res["status"], "OK")
        self.assertAlmostEqual(res["results"]["f@1"]["mismatch_rate"], 0.25)

    def test_online_store_and_materialize(self):
        offline = OfflineStore()
        offline.add("u1", 10, 10, "f@1", 1.0)
        offline.add("u1", 20, 20, "f@1", 2.0)
        online = OnlineStore(ttl_days=5)
        online.materialize(offline, job_day=15)
        self.assertEqual(online.read("u1", 12, "f@1")["f@1"], 1.0)
        self.assertIsNone(online.read("u1", 20, "f@1"))
        online.materialize(offline, job_day=25)
        self.assertEqual(online.read("u1", 22, "f@1")["f@1"], 2.0)

if __name__ == "__main__":
    unittest.main()