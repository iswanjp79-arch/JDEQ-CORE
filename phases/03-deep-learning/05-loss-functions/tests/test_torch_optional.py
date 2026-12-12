import unittest
try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

@unittest.skipUnless(HAS_TORCH, "PyTorch not installed")
class TestTorch(unittest.TestCase):
    def test_parity(self):
        pass
