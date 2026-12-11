import unittest
from code.lstm import LSTMCell

class TestLSTM(unittest.TestCase):
    def test_forward_shape(self):
        cell = LSTMCell(input_dim=2, hidden_dim=3)
        h_prev = [0.0, 0.0, 0.0]
        c_prev = [0.0, 0.0, 0.0]
        h_next, c_next = cell.forward([1.0, 2.0], h_prev, c_prev)
        self.assertEqual(len(h_next), 3)
        self.assertEqual(len(c_next), 3)
        self.assertTrue(all(-1.0 <= v <= 1.0 for v in h_next))

if __name__ == '__main__':
    unittest.main()
