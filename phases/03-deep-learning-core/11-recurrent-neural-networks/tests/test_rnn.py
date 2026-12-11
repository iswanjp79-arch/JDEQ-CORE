import unittest
from code.rnn import SimpleRNN

class TestRNN(unittest.TestCase):
    def test_forward_shape(self):
        rnn = SimpleRNN(input_dim=2, hidden_dim=3)
        out = rnn.forward([[1.0, 2.0], [3.0, 4.0]])
        self.assertEqual(len(out), 3)
        self.assertTrue(all(-1.0 <= val <= 1.0 for val in out))

if __name__ == '__main__':
    unittest.main()
