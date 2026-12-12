import unittest
from core.diagnostics import demonstrate_mse_collapse
class TestDiag(unittest.TestCase):
    def test_collapse(self):
        res = demonstrate_mse_collapse()
        self.assertEqual(res["MSE"], 0.25)
