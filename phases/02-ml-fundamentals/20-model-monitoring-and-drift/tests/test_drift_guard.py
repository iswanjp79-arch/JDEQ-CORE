import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "code")))
from alert_policy import AlertPolicy
from delayed_labels import DelayedLabelJoiner
from drift_statistics import DriftStatistics
from main import run_benchmark
from sqlite_store import SQLiteStore
from telemetry_jsonl import JSONLTelemetry

class TestDriftGuard(unittest.TestCase):
    def test_psi_and_empty_error(self):
        ref = [float(i) for i in range(100)]
        self.assertAlmostEqual(DriftStatistics.calculate_psi(ref, ref), 0.0, places=6)
        with self.assertRaises(ValueError): DriftStatistics.calculate_psi([], ref)
    def test_ks_and_chi2(self):
        ref = [float(i) for i in range(200)]
        d0, p0 = DriftStatistics.ks_2samp(ref, ref)
        self.assertEqual((d0, p0), (0.0, 1.0))
        chi = DriftStatistics.chi_square_test({"app": 350, "store": 150, "web": 500}, {"app": 600, "store": 100, "web": 300})
        self.assertGreater(chi["chi2"], 0.0); self.assertGreater(chi["cramers_v"], 0.1)
    def test_delayed_labels_no_leakage(self):
        j = DelayedLabelJoiner(label_delay_events=500)
        j.register_prediction("P-1", 100, 1, 0.8)
        self.assertFalse(j.ingest_label("P-1", 1, 200))
        self.assertTrue(j.ingest_label("P-1", 1, 600))
        self.assertEqual((len(j.get_available_pairs(550, 0, 200)[0]), j.get_available_pairs(550, 0, 200)[1]), (0, 1))
        self.assertEqual((len(j.get_available_pairs(600, 0, 200)[0]), j.get_available_pairs(600, 0, 200)[1]), (1, 0))
    def test_bonferroni_and_persistence(self):
        pol = AlertPolicy(family_alpha=0.01, active_test_count=50, psi_warn=0.10, psi_drift=0.25, persistence_k=2)
        self.assertAlmostEqual(pol.per_test_alpha, 0.0002, places=6)
        self.assertEqual(pol.update("x", {"psi": 0.30}), "DRIFT_CANDIDATE")
        self.assertEqual(pol.update("x", {"psi": 0.30}), "ALERT")
        self.assertEqual(pol.update("x", {"psi": 0.01}), "RESOLVED")
    def test_sqlite_and_jsonl_cleanup(self):
        fd_db, db_path = tempfile.mkstemp(suffix=".db"); os.close(fd_db)
        fd_jl, jl_path = tempfile.mkstemp(suffix=".jsonl"); os.close(fd_jl)
        try:
            with SQLiteStore(db_path) as st:
                st.record_signal("RUN-1", 3000, "amount", '{"psi":0.01}', "OK")
                st.cursor.execute("SELECT COUNT(*) FROM drift_signals")
                self.assertEqual(st.cursor.fetchone()[0], 1)
            tel = JSONLTelemetry(jl_path, "MJD-TEST", "RUN-1")
            tel.emit("DRIFT_EVAL", {"psi": 0.01})
            with open(jl_path, "r", encoding="utf-8") as fh: self.assertEqual(json.loads(fh.readline())["sequence"], 1)
        finally:
            for p in (db_path, jl_path):
                if os.path.exists(p): os.unlink(p)
    def test_benchmark_9000(self):
        out = run_benchmark(seed=42)
        self.assertEqual(out["total_events"], 9000); self.assertGreater(len(out["alerts"]), 0)

if __name__ == "__main__": unittest.main()