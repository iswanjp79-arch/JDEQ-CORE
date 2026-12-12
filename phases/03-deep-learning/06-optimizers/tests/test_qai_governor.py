import unittest
from qai.optimizer_governor import OptimizerHealthGovernor
class TestQAI(unittest.TestCase):
    def test_governor(self):
        gov = OptimizerHealthGovernor()
        res = gov.diagnose([1e7])
        self.assertIn("DIVERGENCE_DETECTED", res["warnings"])
