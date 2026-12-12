import unittest
try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

@unittest.skipUnless(HAS_TORCH, "PyTorch not installed")
class TestTorchParity(unittest.TestCase):
    def test_parity(self):
        import torch.nn.functional as F
        from core.activations import gelu_exact
        x = torch.tensor([1.0])
        self.assertAlmostEqual(gelu_exact(1.0), F.gelu(x).item(), places=5)

if __name__ == '__main__':
    unittest.main()