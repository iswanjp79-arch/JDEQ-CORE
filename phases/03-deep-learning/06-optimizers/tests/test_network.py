import unittest
from core.network import OptimizerComparisonNetwork
from core.optimizers import SGD
class TestNet(unittest.TestCase):
    def test_train(self):
        net = OptimizerComparisonNetwork()
        losses = net.train(SGD(lr=0.1), epochs=5)
        self.assertEqual(len(losses), 5)
