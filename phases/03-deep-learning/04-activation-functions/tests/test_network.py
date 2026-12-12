import unittest
from core.network import Network

class TestNetwork(unittest.TestCase):
    def test_forward(self):
        net = Network([2, 5, 1])
        out = net.forward([0.0, 0.0])
        self.assertEqual(len(out), 1)

if __name__ == '__main__':
    unittest.main()