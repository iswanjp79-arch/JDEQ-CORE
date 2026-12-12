import unittest
from core.diagnostics import GradientHealthGovernor

class TestDiagnostics(unittest.TestCase):
    def test_vanishing(self):
        gov = GradientHealthGovernor()
        res = gov.diagnose(0.0001, 0.0)
        self.assertIn("VANISHING_GRADIENT", res["warnings"])
        self.assertEqual(res["action_taken"], "NONE")

    def test_exploding(self):
        gov = GradientHealthGovernor()
        res = gov.diagnose(200.0, 0.0)
        self.assertIn("EXPLODING_GRADIENT", res["warnings"])

if __name__ == '__main__':
    unittest.main()