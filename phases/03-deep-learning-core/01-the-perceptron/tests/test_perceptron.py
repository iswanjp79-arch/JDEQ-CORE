import unittest
from code.perceptron import Perceptron

class TestPerceptron(unittest.TestCase):
    def test_and_gate(self):
        X, y = [[0,0],[0,1],[1,0],[1,1]], [0,0,0,1]
        p = Perceptron(2, 0.1); p.fit(X, y, 20)
        self.assertEqual([p.predict(x) for x in X], y)
    def test_or_gate(self):
        X, y = [[0,0],[0,1],[1,0],[1,1]], [0,1,1,1]
        p = Perceptron(2, 0.1); p.fit(X, y, 20)
        self.assertEqual([p.predict(x) for x in X], y)
    def test_xor_not_separable(self):
        X, y = [[0,0],[0,1],[1,0],[1,1]], [0,1,1,0]
        p = Perceptron(2, 0.1); p.fit(X, y, 30)
        self.assertNotEqual([p.predict(x) for x in X], y)

if __name__ == '__main__':
    unittest.main()
