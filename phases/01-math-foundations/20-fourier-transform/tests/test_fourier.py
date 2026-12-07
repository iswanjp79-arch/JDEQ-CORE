import unittest
import numpy as np
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from fourier import dft, fft

class TestFourier(unittest.TestCase):
    def test_dft(self):
        x = np.array([1.0, 2.0, 3.0, 4.0])
        self.assertTrue(np.allclose(dft(x), np.fft.fft(x)))
    def test_fft(self):
        x = np.array([1.0, 2.0, 3.0, 4.0])
        self.assertTrue(np.allclose(fft(x), np.fft.fft(x)))

if __name__ == '__main__': unittest.main()