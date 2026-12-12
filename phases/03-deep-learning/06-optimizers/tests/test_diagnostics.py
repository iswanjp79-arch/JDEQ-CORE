import unittest
from core.diagnostics import detect_divergence
class TestDiag(unittest.TestCase):
    def test_divergence(self):
        self.assertTrue(detect_divergence([1.0, 1e7]))
        self.assertFalse(detect_divergence([1.0, 0.5]))
