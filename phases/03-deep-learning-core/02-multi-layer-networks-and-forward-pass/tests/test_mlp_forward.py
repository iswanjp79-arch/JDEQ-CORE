import unittest
from code.mlp_forward import sigmoid, relu, tanh, DenseLayer, MLPForward

class TestMLP(unittest.TestCase):
    def test_act(self):
        self.assertAlmostEqual(sigmoid(0), 0.5); self.assertEqual(relu(-1), 0.0); self.assertAlmostEqual(tanh(0), 0.0)
    def test_xor(self):
        net = MLPForward([DenseLayer([[10.0, 10.0], [-10.0, -10.0]], [-5.0, 15.0], sigmoid), DenseLayer([[10.0, 10.0]], [-15.0], sigmoid)])
        self.assertLess(net.forward([0.0, 0.0])[0], 0.5); self.assertGreater(net.forward([0.0, 1.0])[0], 0.5)
        self.assertGreater(net.forward([1.0, 0.0])[0], 0.5); self.assertLess(net.forward([1.0, 1.0])[0], 0.5)

if __name__ == '__main__':
    unittest.main()
