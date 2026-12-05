import unittest
import math
import random
import importlib.util
from pathlib import Path

PROB_PATH = Path(__file__).resolve().parents[1] / 'code' / 'probability.py'
spec = importlib.util.spec_from_file_location("probability", PROB_PATH)
prob = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prob)

class TestProbability(unittest.TestCase):
    def test_factorial(self):
        self.assertEqual(prob.factorial(5), 120)
        self.assertEqual(prob.factorial(0), 1)

    def test_factorial_invalid(self):
        with self.assertRaises(ValueError): prob.factorial(-1)
        with self.assertRaises(ValueError): prob.factorial(2.5)

    def test_combinations(self):
        self.assertEqual(prob.combinations(5, 2), 10)
        self.assertEqual(prob.combinations(5, 0), 1)

    def test_combinations_invalid(self):
        with self.assertRaises(ValueError): prob.combinations(2, 5)
        with self.assertRaises(ValueError): prob.combinations(-1, 0)

    def test_conditional_probability(self):
        self.assertAlmostEqual(prob.conditional_probability(0.2, 0.5), 0.4, places=9)

    def test_conditional_probability_invalid(self):
        with self.assertRaises(ValueError): prob.conditional_probability(0.1, 0)
        with self.assertRaises(ValueError): prob.conditional_probability(0.6, 0.5)

    def test_bernoulli_pmf(self):
        self.assertAlmostEqual(prob.bernoulli_pmf(1, 0.7), 0.7, places=9)
        self.assertAlmostEqual(prob.bernoulli_pmf(0, 0.7), 0.3, places=9)

    def test_bernoulli_pmf_invalid(self):
        with self.assertRaises(ValueError): prob.bernoulli_pmf(2, 0.7)
        with self.assertRaises(ValueError): prob.bernoulli_pmf(1, 1.5)

    def test_categorical_pmf(self):
        probs = [0.2, 0.3, 0.5]
        self.assertAlmostEqual(prob.categorical_pmf(1, probs), 0.3, places=9)

    def test_categorical_pmf_invalid(self):
        with self.assertRaises(ValueError): prob.categorical_pmf(0, [0.5, 0.6])
        with self.assertRaises(ValueError): prob.categorical_pmf(5, [0.5, 0.5])
        with self.assertRaises(ValueError): prob.categorical_pmf(0, [-0.5, 1.5])

    def test_poisson_pmf(self):
        self.assertAlmostEqual(prob.poisson_pmf(2, 3.0), math.exp(-3.0) * 9.0 / 2.0, places=9)

    def test_poisson_lam_zero(self):
        self.assertEqual(prob.poisson_pmf(0, 0.0), 1.0)
        self.assertEqual(prob.poisson_pmf(1, 0.0), 0.0)
        self.assertEqual(prob.poisson_pmf(5, 0.0), 0.0)

    def test_poisson_pmf_invalid(self):
        with self.assertRaises(ValueError): prob.poisson_pmf(2, -1)
        with self.assertRaises(ValueError): prob.poisson_pmf(-1, 3.0)

    def test_uniform_pdf(self):
        self.assertAlmostEqual(prob.uniform_pdf(0.5, 0, 1), 1.0, places=9)
        self.assertEqual(prob.uniform_pdf(2.0, 0, 1), 0.0)

    def test_uniform_pdf_invalid(self):
        with self.assertRaises(ValueError): prob.uniform_pdf(0.5, 1, 0)

    def test_normal_pdf(self):
        self.assertAlmostEqual(prob.normal_pdf(0, 0, 1), 1.0 / math.sqrt(2.0 * math.pi), places=9)

    def test_normal_pdf_invalid(self):
        with self.assertRaises(ValueError): prob.normal_pdf(0, 0, 0)
        with self.assertRaises(ValueError): prob.normal_pdf(0, 0, -1)

    def test_exponential_pdf(self):
        self.assertAlmostEqual(prob.exponential_pdf(1, 1), math.exp(-1.0), places=9)
        self.assertAlmostEqual(prob.exponential_pdf(0, 2.0), 2.0, places=9)

    def test_exponential_pdf_invalid(self):
        with self.assertRaises(ValueError): prob.exponential_pdf(-1, 1)
        with self.assertRaises(ValueError): prob.exponential_pdf(1, 0)

    def test_expected_value(self):
        self.assertAlmostEqual(prob.expected_value([1, 2, 3], [0.2, 0.3, 0.5]), 2.3, places=9)

    def test_variance(self):
        self.assertAlmostEqual(prob.variance([1, 2, 3], [0.2, 0.3, 0.5]), 0.61, places=9)

    def test_joint_to_marginals(self):
        joint = [[0.1, 0.2], [0.3, 0.4]]
        row, col = prob.joint_to_marginals(joint)
        self.assertEqual(len(row), 2)
        self.assertEqual(len(col), 2)
        self.assertAlmostEqual(row[0], 0.3, places=9)
        self.assertAlmostEqual(row[1], 0.7, places=9)
        self.assertAlmostEqual(col[0], 0.4, places=9)
        self.assertAlmostEqual(col[1], 0.6, places=9)

    def test_check_independence(self):
        joint_indep = [[0.12, 0.18], [0.28, 0.42]]
        self.assertTrue(prob.check_independence(joint_indep))
        joint_dep = [[0.2, 0.1], [0.2, 0.5]]
        self.assertFalse(prob.check_independence(joint_dep))

    def test_sample_bernoulli(self):
        rng = random.Random(42)
        samples = [prob.sample_bernoulli(0.7, rng) for _ in range(200)]
        self.assertIn(0, samples)
        self.assertIn(1, samples)

    def test_sample_categorical(self):
        rng = random.Random(42)
        samples = [prob.sample_categorical([0.1, 0.0, 0.9], rng) for _ in range(200)]
        self.assertIn(0, samples)
        self.assertIn(2, samples)
        self.assertNotIn(1, samples)

    def test_sample_normal_box_muller(self):
        rng = random.Random(42)
        samples = [prob.sample_normal_box_muller(0, 1, rng) for _ in range(200)]
        self.assertTrue(any(s > 0 for s in samples))
        self.assertTrue(any(s < 0 for s in samples))

    def test_sample_exponential(self):
        rng = random.Random(42)
        samples = [prob.sample_exponential(1.0, rng) for _ in range(200)]
        self.assertTrue(all(s >= 0 for s in samples))

    def test_softmax(self):
        logits = [1.0, 2.0, 3.0]
        sm = prob.softmax(logits)
        self.assertAlmostEqual(sum(sm), 1.0, places=9)
        self.assertGreater(sm[2], sm[1])
        self.assertGreater(sm[1], sm[0])

    def test_log_softmax(self):
        logits = [1.0, 2.0, 3.0]
        lsm = prob.log_softmax(logits)
        sm = prob.softmax(logits)
        for i in range(3):
            self.assertAlmostEqual(lsm[i], math.log(sm[i]), places=9)

    def test_cross_entropy_loss(self):
        logits = [2.0, 0.5, -1.0, 3.0, 0.1]
        loss = prob.cross_entropy_loss(logits, 3)
        self.assertAlmostEqual(loss, 0.420881199680712, places=9)

    def test_sequence_log_prob(self):
        log_probs = [math.log(0.01)] * 50
        self.assertAlmostEqual(prob.sequence_log_prob(log_probs), -230.25850929940455, places=9)

    def test_demonstrate_clt(self):
        rng = random.Random(42)
        means = prob.demonstrate_clt(200, rng)
        self.assertEqual(len(means), 200)
        avg = sum(means) / len(means)
        self.assertTrue(0.4 < avg < 0.6)

    def test_seed_determinism(self):
        rng1 = random.Random(42)
        rng2 = random.Random(42)
        for _ in range(5):
            v1 = prob.sample_normal_box_muller(0, 1, rng1)
            v2 = prob.sample_normal_box_muller(0, 1, rng2)
            self.assertEqual(v1, v2)

    def test_softmax_stability(self):
        logits = [1000.0, 1001.0, 1002.0]
        sm = prob.softmax(logits)
        self.assertAlmostEqual(sum(sm), 1.0, places=9)
        self.assertFalse(any(math.isnan(x) for x in sm))

    def test_expected_value_invalid(self):
        with self.assertRaises(ValueError): prob.expected_value([1, 2], [0.5, 0.6])
        with self.assertRaises(ValueError): prob.expected_value([], [])

    def test_sequence_log_prob_empty(self):
        self.assertEqual(prob.sequence_log_prob([]), 0.0)

    def test_cross_entropy_invalid_target(self):
        with self.assertRaises(ValueError): prob.cross_entropy_loss([1.0, 2.0], 5)

    def test_joint_to_marginals_invalid(self):
        with self.assertRaises(ValueError): prob.joint_to_marginals([])
        with self.assertRaises(ValueError): prob.joint_to_marginals([[1.0, 0.0], [1.0]])

    def test_log_softmax_matches_manual(self):
        logits = [0.0, 1.0, 2.0]
        lsm = prob.log_softmax(logits)
        sm = prob.softmax(logits)
        for i in range(3):
            self.assertAlmostEqual(lsm[i], math.log(sm[i]), places=9)

    def test_variance_manual(self):
        vals = [0.0, 1.0, 2.0]
        probs = [0.5, 0.3, 0.2]
        ev = 0.0 * 0.5 + 1.0 * 0.3 + 2.0 * 0.2
        var = 0.5 * (0.0 - ev) ** 2 + 0.3 * (1.0 - ev) ** 2 + 0.2 * (2.0 - ev) ** 2
        self.assertAlmostEqual(prob.variance(vals, probs), var, places=9)

    def test_bernoulli_symmetry(self):
        for p in (0.0, 0.25, 0.5, 0.75, 1.0):
            total = prob.bernoulli_pmf(0, p) + prob.bernoulli_pmf(1, p)
            self.assertAlmostEqual(total, 1.0, places=9)

if __name__ == '__main__':
    unittest.main()
