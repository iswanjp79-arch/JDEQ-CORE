import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from complex_numbers import Complex

class TestComplex(unittest.TestCase):
    def test_add(self):
        c1 = Complex(1, 2)
        c2 = Complex(3, 4)
        self.assertEqual(c1 + c2, Complex(4, 6))
        self.assertEqual(c1 + 5, Complex(6, 2))
        self.assertEqual(5 + c1, Complex(6, 2))

    def test_sub(self):
        self.assertEqual(Complex(1, 2) - Complex(3, 4), Complex(-2, -2))

    def test_mul(self):
        self.assertEqual(Complex(1, 2) * Complex(3, 4), Complex(-5, 10))

    def test_div(self):
        self.assertEqual(Complex(1, 2) / Complex(3, 4), Complex(0.44, 0.08))

    def test_abs(self):
        self.assertAlmostEqual(abs(Complex(3, 4)), 5.0)

    def test_conjugate(self):
        self.assertEqual(Complex(1, 2).conjugate(), Complex(1, -2))

if __name__ == '__main__':
    unittest.main()