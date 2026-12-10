import unittest
import math
import random
import importlib.util
from pathlib import Path

AUTODIFF_PATH = Path(__file__).resolve().parents[1] / 'code' / 'autodiff.py'
spec = importlib.util.spec_from_file_location("autodiff", AUTODIFF_PATH)
autodiff = importlib.util.module_from_spec(spec)
spec.loader.exec_module(autodiff)

Value = autodiff.Value
Dual = autodiff.Dual
Neuron = autodiff.Neuron
Layer = autodiff.Layer
MLP = autodiff.MLP
gradient_check = autodiff.gradient_check

class TestAutodiff(unittest.TestCase):
    def test_manual_check(self):
        x1 = Value(2.0)
        x2 = Value(3.0)
        y = (x1 * x2 + 1).relu()
        y.backward()
        self.assertEqual(y.data, 7.0)
        self.assertEqual(x1.grad, 3.0)
        self.assertEqual(x2.grad, 2.0)

    def test_shared_node(self):
        x = Value(3.0)
        y = x + x
        y.backward()
        self.assertEqual(x.grad, 2.0)

        x2 = Value(3.0)
        y2 = x2 * x2
        y2.backward()
        self.assertEqual(x2.grad, 6.0)

    def test_operations(self):
        x = Value(2.0)
        y = x ** 3
        y.backward()
        self.assertEqual(x.grad, 12.0)

        x2 = Value(5.0)
        y2 = x2 - 2
        y2.backward()
        self.assertEqual(x2.grad, 1.0)

        x3 = Value(10.0)
        y3 = x3 / 2
        y3.backward()
        self.assertEqual(x3.grad, 0.5)

        x4 = Value(1.0)
        y4 = (x4 * 2).exp()
        y4.backward()
        self.assertAlmostEqual(x4.grad, 2 * math.exp(2.0))

        x5 = Value(math.e)
        y5 = x5.log()
        y5.backward()
        self.assertAlmostEqual(x5.grad, 1.0 / math.e)

        x6 = Value(0.5)
        y6 = x6.tanh()
        y6.backward()
        self.assertAlmostEqual(x6.grad, 1 - math.tanh(0.5)**2)

    def test_gradient_check(self):
        def expr(x):
            return (x ** 3 + x * 2 + 1).tanh()
        ad, num, diff = gradient_check(expr, 0.5)
        self.assertLess(diff, 1e-5)

    def test_dual_parity(self):
        d = Dual(2.0, 1.0)
        res_d = (d * d + d).tanh()
        v = Value(2.0)
        res_v = (v * v + v).tanh()
        res_v.backward()
        self.assertAlmostEqual(res_d.der, v.grad, places=9)

    def test_xor_convergence(self):
        random.seed(42)
        model = MLP([2, 4, 1])
        xs = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        ys = [-1.0, 1.0, 1.0, -1.0]

        initial_loss = None
        for step in range(100):
            preds = [model(x) for x in xs]
            loss = sum((p - y) ** 2 for p, y in zip(preds, ys))
            if step == 0:
                initial_loss = loss.data
            for p in model.parameters():
                p.grad = 0.0
            loss.backward()
            for p in model.parameters():
                p.data -= 0.05 * p.grad

        final_loss = loss.data
        self.assertLess(final_loss, initial_loss)
        for x, y in zip(xs, ys):
            pred = model(x).data
            self.assertTrue((pred > 0 and y > 0) or (pred < 0 and y < 0), f"pred {pred} vs target {y}")

if __name__ == '__main__':
    unittest.main()
