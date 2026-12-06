import unittest
import math
import sys
import os
import random

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../phases/01-math-foundations/16-sampling-methods/code')))

from sampling import (
    sample_uniform, sample_exponential_inverse_cdf, sample_cauchy_inverse_cdf,
    sample_categorical, rejection_sample, importance_sampling_estimate,
    self_normalized_importance_sampling, monte_carlo_pi, monte_carlo_integral,
    metropolis_hastings, gibbs_sampling_2d, softmax, temperature_sample,
    top_k_sample, top_p_sample, reparam_sample, reparam_gradient,
    gumbel_sample, gumbel_softmax, stratified_sample_1d, ddpm_forward_step
)


class TestSampling(unittest.TestCase):
    def test_sample_uniform_range(self):
        rng = random.Random(0)
        for _ in range(100):
            v = sample_uniform(2.0, 5.0, rng)
            self.assertGreaterEqual(v, 2.0)
            self.assertLess(v, 5.0)

    def test_sample_uniform_deterministic(self):
        rng1 = random.Random(42)
        rng2 = random.Random(42)
        v1 = sample_uniform(0.0, 1.0, rng1)
        v2 = sample_uniform(0.0, 1.0, rng2)
        self.assertAlmostEqual(v1, v2, places=9)

    def test_exponential_inverse_cdf_mean(self):
        rng = random.Random(0)
        n = 5000
        total = sum(sample_exponential_inverse_cdf(2.0, rng) for _ in range(n))
        mean = total / n
        self.assertAlmostEqual(mean, 0.5, delta=0.1)

    def test_exponential_inverse_cdf_positive(self):
        rng = random.Random(0)
        for _ in range(50):
            v = sample_exponential_inverse_cdf(1.5, rng)
            self.assertGreater(v, 0.0)

    def test_cauchy_inverse_cdf_median(self):
        rng = random.Random(0)
        vals = sorted(sample_cauchy_inverse_cdf(0.0, 1.0, rng) for _ in range(5000))
        median = vals[len(vals) // 2]
        self.assertAlmostEqual(median, 0.0, delta=0.3)

    def test_sample_categorical_distribution(self):
        rng = random.Random(0)
        counts = [0, 0, 0]
        probs = [0.2, 0.5, 0.3]
        n = 5000
        for _ in range(n):
            i = sample_categorical(probs, rng)
            counts[i] += 1
        freqs = [c / n for c in counts]
        for f, p in zip(freqs, probs):
            self.assertAlmostEqual(f, p, delta=0.05)

    def test_sample_categorical_deterministic(self):
        rng1 = random.Random(7)
        rng2 = random.Random(7)
        probs = [0.4, 0.6]
        for _ in range(20):
            self.assertEqual(sample_categorical(probs, rng1), sample_categorical(probs, rng2))

    def test_rejection_sample_bounded(self):
        rng = random.Random(0)
        target = lambda x: 1.0 if 0.0 <= x <= 1.0 else 0.0
        prop_sample = lambda r: r.uniform(-1.0, 2.0)
        prop_density = lambda x: 1.0 / 3.0
        for _ in range(20):
            v = rejection_sample(target, prop_sample, prop_density, 3.0, rng)
            self.assertGreaterEqual(v, 0.0)
            self.assertLessEqual(v, 1.0)

    def test_importance_sampling_mean(self):
        rng = random.Random(42)
        f = lambda x: x
        target_density = lambda x: math.exp(-0.5 * ((x - 1.0) ** 2)) / math.sqrt(2.0 * math.pi)
        prop_sampler = lambda r: r.gauss(0.0, 2.0)
        prop_density = lambda x: math.exp(-0.5 * ((x / 2.0) ** 2)) / (2.0 * math.sqrt(2.0 * math.pi))
        est = importance_sampling_estimate(f, target_density, prop_sampler, prop_density, 5000, rng)
        self.assertAlmostEqual(est, 1.0, delta=0.15)

    def test_self_normalized_is(self):
        rng = random.Random(42)
        f = lambda x: x
        unnorm_target = lambda x: math.exp(-0.5 * ((x - 1.0) ** 2))
        prop_sampler = lambda r: r.gauss(0.0, 2.0)
        prop_density = lambda x: math.exp(-0.5 * ((x / 2.0) ** 2)) / (2.0 * math.sqrt(2.0 * math.pi))
        est = self_normalized_importance_sampling(f, unnorm_target, prop_sampler, prop_density, 5000, rng)
        self.assertAlmostEqual(est, 1.0, delta=0.15)

    def test_monte_carlo_pi_approx(self):
        rng = random.Random(42)
        pi_est = monte_carlo_pi(10000, rng)
        self.assertAlmostEqual(pi_est, math.pi, delta=0.15)

    def test_monte_carlo_integral_linear(self):
        rng = random.Random(0)
        est = monte_carlo_integral(lambda x: x, 0.0, 1.0, 5000, rng)
        self.assertAlmostEqual(est, 0.5, delta=0.05)

    def test_metropolis_hastings_mean(self):
        rng = random.Random(0)
        target = lambda x: math.exp(-0.5 * x * x)
        samples = metropolis_hastings(target, 0.0, 3000, 1.0, rng)
        mean = sum(samples) / len(samples)
        self.assertAlmostEqual(mean, 0.0, delta=0.3)

    def test_metropolis_hastings_length(self):
        rng = random.Random(0)
        samples = metropolis_hastings(lambda x: 1.0, 0.0, 500, 0.5, rng)
        self.assertEqual(len(samples), 500)

    def test_gibbs_sampling_2d_length(self):
        rng = random.Random(0)
        cond_x = lambda y, r: r.gauss(y, 0.1)
        cond_y = lambda x, r: r.gauss(x, 0.1)
        samples = gibbs_sampling_2d(cond_x, cond_y, (0.0, 0.0), 200, rng)
        self.assertEqual(len(samples), 200)

    def test_softmax_sums_to_1(self):
        s = softmax([1.0, 2.0, 3.0])
        self.assertAlmostEqual(sum(s), 1.0, places=9)

    def test_softmax_monotonic(self):
        s = softmax([1.0, 2.0, 3.0])
        self.assertLess(s[0], s[1])
        self.assertLess(s[1], s[2])

    def test_temperature_sample_high_temp(self):
        rng = random.Random(0)
        counts = [0, 0, 0]
        n = 3000
        for _ in range(n):
            i = temperature_sample([0.0, 0.0, 0.0], 10.0, rng)
            counts[i] += 1
        freqs = [c / n for c in counts]
        for f in freqs:
            self.assertAlmostEqual(f, 1.0 / 3.0, delta=0.1)

    def test_temperature_sample_invalid(self):
        rng = random.Random(0)
        with self.assertRaises(ValueError):
            temperature_sample([1.0, 2.0], 0.0, rng)

    def test_top_k_sample_bounded(self):
        rng = random.Random(0)
        logits = [1.0, 5.0, 3.0, 2.0]
        for _ in range(50):
            idx = top_k_sample(logits, 2, rng)
            self.assertIn(idx, [1, 2])

    def test_top_k_invalid(self):
        rng = random.Random(0)
        with self.assertRaises(ValueError):
            top_k_sample([1.0, 2.0], 0, rng)

    def test_top_p_sample_bounded(self):
        rng = random.Random(0)
        logits = [1.0, 2.0, 3.0, 4.0]
        for _ in range(50):
            idx = top_p_sample(logits, 0.5, rng)
            self.assertEqual(idx, 3)

    def test_top_p_invalid(self):
        rng = random.Random(0)
        with self.assertRaises(ValueError):
            top_p_sample([1.0, 2.0], 1.5, rng)

    def test_reparam_sample_mean(self):
        rng = random.Random(0)
        n = 3000
        total = sum(reparam_sample(2.0, 0.5, rng) for _ in range(n))
        mean = total / n
        self.assertAlmostEqual(mean, 2.0, delta=0.15)

    def test_reparam_gradient_correct(self):
        gm, gs = reparam_gradient(3.0, 2.0, 0.5)
        self.assertAlmostEqual(gm, 1.0, places=9)
        self.assertAlmostEqual(gs, (3.0 - 2.0) / 0.5, places=9)

    def test_gumbel_sample_positive_domain(self):
        rng = random.Random(0)
        for _ in range(50):
            g = gumbel_sample(rng)
            self.assertTrue(math.isfinite(g))

    def test_gumbel_softmax_sum(self):
        rng = random.Random(0)
        gs = gumbel_softmax([1.0, 2.0, 3.0], 0.5, rng)
        self.assertAlmostEqual(sum(gs), 1.0, places=9)

    def test_stratified_sample_coverage(self):
        rng = random.Random(0)
        samples = stratified_sample_1d(0.0, 1.0, 10, rng)
        self.assertEqual(len(samples), 10)
        for i in range(10):
            self.assertGreaterEqual(samples[i], i * 0.1)
            self.assertLess(samples[i], (i + 1) * 0.1 + 1e-9)

    def test_ddpm_forward_step(self):
        rng = random.Random(0)
        xt, eps = ddpm_forward_step(1.0, 0.1, rng)
        self.assertTrue(math.isfinite(xt))
        self.assertTrue(math.isfinite(eps))


if __name__ == '__main__':
    unittest.main()
