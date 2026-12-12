import unittest
from core.network import LossComparisonNetwork
class TestNet(unittest.TestCase):
    def test_train(self):
        net = LossComparisonNetwork()
        self.assertTrue(len(net.train(5)["grad_norms"]) == 5)
