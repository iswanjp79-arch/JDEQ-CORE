import unittest
from code.conv1d import conv1d

class TestConv1D(unittest.TestCase):
    def test_conv1d_basic(self):
        signal = [1.0, 2.0, 3.0, 4.0]
        kernel = [1.0, -1.0]
        self.assertEqual(conv1d(signal, kernel), [-1.0, -1.0, -1.0])

    def test_conv1d_stride(self):
        signal = [1.0, 2.0, 3.0, 4.0, 5.0]
        kernel = [1.0, 1.0]
        self.assertEqual(conv1d(signal, kernel, stride=2), [3.0, 7.0])

if __name__ == '__main__':
    unittest.main()
