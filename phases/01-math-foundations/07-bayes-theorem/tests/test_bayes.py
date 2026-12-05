import unittest
import math
import random
import importlib.util
from pathlib import Path

BAYES_PATH = Path(__file__).resolve().parents[1] / 'code' / 'bayes.py'
spec = importlib.util.spec_from_file_location("bayes", BAYES_PATH)
bayes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bayes)

class TestBayes(unittest.TestCase):
    def test_total_probability_medical(self):
        prior = 0.0001
        likelihood = 0.99
        fpr = 0.01
        evidence = bayes.total_probability_evidence(prior, likelihood, fpr)
        self.assertAlmostEqual(evidence, 0.010098, places=9)

    def test_bayes_posterior_medical(self):
        prior = 0.0001
        likelihood = 0.99
        fpr = 0.01
        posterior = bayes.bayes_posterior(prior, likelihood, fpr)
        self.assertAlmostEqual(posterior, 0.00980392156862745, places=9)

    def test_bayes_sequential_two_positives(self):
        prior = 0.0001
        likelihood = 0.99
        fpr = 0.01
        post1 = bayes.bayes_posterior(prior, likelihood, fpr)
        post2 = bayes.bayes_posterior(post1, likelihood, fpr)
        self.assertAlmostEqual(post2, 0.495, places=3) # 0.495 approximately

    def test_bayes_spam_example(self):
        prior = 0.3
        p_lottery_spam = 0.05
        p_lottery_ham = 0.001
        # P(E) = 0.05*0.3 + 0.001*0.7 = 0.015 + 0.0007 = 0.0157
        evidence = bayes.total_probability_evidence(prior, p_lottery_spam, p_lottery_ham)
        self.assertAlmostEqual(evidence, 0.0157, places=9)
        posterior = bayes.bayes_posterior(prior, p_lottery_spam, p_lottery_ham)
        self.assertAlmostEqual(posterior, 0.9554140127388535, places=9)

    def test_domain_boundaries(self):
        with self.assertRaises(ValueError):
            bayes.bayes_posterior(-0.1, 0.5, 0.1)
        with self.assertRaises(ValueError):
            bayes.bayes_posterior(1.1, 0.5, 0.1)

    def test_evidence_zero(self):
        with self.assertRaises(ValueError):
            bayes.total_probability_evidence(0, 0, 0)

    def test_naive_bayes_train_validation(self):
        nb = bayes.NaiveBayesClassifier()
        with self.assertRaises(ValueError):
            nb.train(["a"], ["b", "c"])

    def test_naive_bayes_smoothing(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["spam", "eggs"], ["ham", "eggs"]], ["spam", "ham"])
        log_probs = nb.predict_log_proba(["spam"])
        self.assertTrue(all(not math.isnan(lp) for lp in log_probs.values()))

    def test_naive_bayes_oov(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["spam", "eggs"], ["ham", "eggs"]], ["spam", "ham"])
        log_probs = nb.predict_log_proba(["unknown_word"])
        # Should equal class priors since OOV words are ignored
        self.assertAlmostEqual(log_probs["spam"], log_probs["ham"], places=9)

    def test_naive_bayes_empty_doc(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["spam"], ["ham"]], ["spam", "ham"])
        log_probs = nb.predict_log_proba([])
        self.assertAlmostEqual(log_probs["spam"], log_probs["ham"], places=9)

    def test_naive_bayes_normalized(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["a", "b"], ["b", "c"]], ["x", "y"])
        log_probs = nb.predict_log_proba(["a", "b"])
        sum_exp = sum(math.exp(lp) for lp in log_probs.values())
        self.assertAlmostEqual(sum_exp, 1.0, places=9)

    def test_naive_bayes_tie_break(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["a"], ["a"]], ["class_b", "class_a"])
        log_probs = nb.predict_log_proba(["a"])
        self.assertAlmostEqual(log_probs["class_a"], log_probs["class_b"], places=9)
        # Ties are broken by alphabetical order: "class_a" < "class_b"
        self.assertEqual(nb.predict(["a"]), "class_a")

    def test_naive_bayes_top_words(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["a", "a", "b"], ["c"]], ["x", "y"])
        top = nb.top_words("x", n=2)
        self.assertEqual(top[0][0], "a")
        self.assertEqual(top[1][0], "b")

    def test_mle_valid(self):
        self.assertAlmostEqual(bayes.mle_bernoulli_estimate(7, 10), 0.7, places=9)

    def test_mle_invalid(self):
        with self.assertRaises(ValueError):
            bayes.mle_bernoulli_estimate(3, 0)
        with self.assertRaises(ValueError):
            bayes.mle_bernoulli_estimate(11, 10)

    def test_map_mode_vs_mean(self):
        # Data: 7 heads, 3 tails. Prior Beta(2,2)
        # Posterior Beta(9,5)
        # Mean: 9/14 = 0.6428571429
        # Mode: (9-1)/(9+5-2) = 8/12 = 0.6666666667
        mode = bayes.map_beta_binomial_estimate(7, 10, 2, 2)
        self.assertAlmostEqual(mode, 0.6666666666666666, places=9)
        mean = (2 + 7) / (2 + 2 + 10)
        self.assertAlmostEqual(mean, 0.6428571428571429, places=9)
        self.assertNotAlmostEqual(mode, mean, places=9)

    def test_map_boundary(self):
        # Prior Beta(1,2), k=0, n=1 -> Posterior Beta(1, 3)
        # a'=1 (not >1), b'=3 (>1)
        with self.assertRaises(ValueError):
            bayes.map_beta_binomial_estimate(0, 1, 1, 2)

    def test_beta_binomial_update(self):
        a, b = bayes.beta_binomial_update(1, 1, 7, 3)
        self.assertEqual((a, b), (8, 4))
        a, b = bayes.beta_binomial_update(a, b, 5, 5)
        self.assertEqual((a, b), (13, 9))
        # Batch update
        a, b = bayes.beta_binomial_update(1, 1, 12, 8)
        self.assertEqual((a, b), (13, 9))

    def test_monte_carlo_deterministic(self):
        rng = random.Random(42)
        prob = bayes.estimate_prob_b_gt_a((51, 951), (66, 936), 1000, rng)
        self.assertTrue(0 <= prob <= 1)
        # Verify same seed gives same result
        rng2 = random.Random(42)
        prob2 = bayes.estimate_prob_b_gt_a((51, 951), (66, 936), 1000, rng2)
        self.assertEqual(prob, prob2)

    def test_monte_carlo_invalid(self):
        rng = random.Random(42)
        with self.assertRaises(ValueError):
            bayes.estimate_prob_b_gt_a((51, 951), (66, 936), 0, rng)
        with self.assertRaises(ValueError):
            bayes.estimate_prob_b_gt_a((0, 951), (66, 936), 1000, rng)

    def test_top_words_empty_class(self):
        nb = bayes.NaiveBayesClassifier(smoothing=1.0)
        nb.train([["a"], ["b"]], ["x", "y"])
        top = nb.top_words("x", n=5)
        self.assertEqual(len(top), 2)

if __name__ == '__main__':
    unittest.main()
