import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from perceptron import (
    ConstructiveXORNetwork,
    DeterministicPolicyGate,
    MultilayerPerceptron,
    Perceptron,
    SynapticGatekeeper,
)


class TestPerceptronP03L01(unittest.TestCase):
    def test_01_weighted_sum_and_bias(self):
        p = Perceptron(n_inputs=2, seed=42)
        p.weights = [1.0, 2.0]
        p.bias = 0.5
        self.assertAlmostEqual(p.weighted_sum([1.0, 1.0]), 3.5)

    def test_02_step_activation_boundary(self):
        p = Perceptron(n_inputs=1, seed=42)
        p.weights = [1.0]
        p.bias = 0.0
        self.assertEqual(p.predict([0.0]), 1)
        self.assertEqual(p.predict([-0.0001]), 0)

    def test_03_and_or_not_separability(self):
        X2 = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        p_and = Perceptron(n_inputs=2, seed=42)
        p_and.fit(X2, [0, 0, 0, 1], epochs=100)
        self.assertEqual([p_and.predict(x) for x in X2], [0, 0, 0, 1])

        p_or = Perceptron(n_inputs=2, seed=42)
        p_or.fit(X2, [0, 1, 1, 1], epochs=100)
        self.assertEqual([p_or.predict(x) for x in X2], [0, 1, 1, 1])

        p_not = Perceptron(n_inputs=1, seed=42)
        p_not.fit([[0.0], [1.0]], [1, 0], epochs=100)
        self.assertEqual([p_not.predict([0.0]), p_not.predict([1.0])], [1, 0])

    def test_04_xor_failure_single_perceptron(self):
        p = Perceptron(n_inputs=2, seed=42)
        X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        y = [0, 1, 1, 0]
        p.fit(X, y, epochs=100)
        self.assertNotEqual([p.predict(x) for x in X], y)

    def test_05_xor_constructive_multilayer(self):
        net = ConstructiveXORNetwork()
        X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        self.assertEqual([net.predict(x) for x in X], [0, 1, 1, 0])

    def test_06_xor_multilayer_backprop(self):
        mlp = MultilayerPerceptron(n_inputs=2, n_hidden=4, seed=42)
        X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        y = [0, 1, 1, 0]
        loss = mlp.fit(X, y, epochs=5000, lr=0.5)
        self.assertEqual([mlp.predict(x) for x in X], y)
        self.assertLess(loss, 0.05)

    def test_07_training_reproducibility(self):
        X = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
        y = [0, 1, 1, 0]
        m1 = MultilayerPerceptron(seed=42)
        m2 = MultilayerPerceptron(seed=42)
        m1.fit(X, y, epochs=500, lr=0.5)
        m2.fit(X, y, epochs=500, lr=0.5)
        self.assertEqual(m1.w1, m2.w1)
        self.assertEqual(m1.w2, m2.w2)

    def test_08_nan_inf_and_shape_rejection(self):
        p = Perceptron(n_inputs=2, seed=42)
        with self.assertRaises(ValueError):
            p.weighted_sum([float("nan"), 1.0])
        with self.assertRaises(ValueError):
            p.weighted_sum([float("inf"), 1.0])
        with self.assertRaises(ValueError):
            p.weighted_sum([1.0])

    def test_09_protected_node_and_vault_exclusion(self):
        gk = SynapticGatekeeper()
        for blocked in ["NODE-05", "Infinix X653C", "04_L4_DATA_VAULT"]:
            res = gk.route([0.2] * 6, timestamp=0.0, current_time=1.0, node_id=blocked)
            self.assertEqual(res["decision"], "BLOCKED")

    def test_10_unknown_model_version_and_stale_ttl(self):
        with self.assertRaises(ValueError):
            SynapticGatekeeper(model_version="v9.9.9")
        gk = SynapticGatekeeper(model_version="v1.0.0", ttl=5.0)
        res = gk.route([0.2] * 6, timestamp=0.0, current_time=10.0, node_id="NODE-01")
        self.assertEqual(res["decision"], "HOLD")


if __name__ == "__main__":
    unittest.main()
