import unittest
from core.losses import mse, mse_gradient, binary_cross_entropy, bce_gradient, softmax, categorical_cross_entropy, label_smoothed_cce, cosine_similarity, contrastive_loss, huber_loss, focal_loss, triplet_loss, kl_divergence

class TestLosses(unittest.TestCase):
    def test_mse(self):
        self.assertAlmostEqual(mse([0.5], [1.0]), 0.25)
    def test_bce(self):
        self.assertAlmostEqual(binary_cross_entropy([0.5], [1.0]), 0.693147, places=5)
    def test_softmax(self):
        self.assertAlmostEqual(sum(softmax([1.0, 2.0])), 1.0)
    def test_cce(self):
        self.assertAlmostEqual(categorical_cross_entropy([0.5, 0.5], [1.0, 0.0]), 0.693147, places=5)
    def test_label_smoothed(self):
        self.assertGreater(label_smoothed_cce([0.9, 0.1], [1.0, 0.0]), 0.0)
    def test_cosine(self):
        self.assertAlmostEqual(cosine_similarity([1.0, 0.0], [1.0, 0.0]), 1.0)
    def test_contrastive(self):
        self.assertGreater(contrastive_loss([[1.0], [0.0]], [[1.0], [0.0]]), 0.0)
    def test_huber(self):
        self.assertAlmostEqual(huber_loss([0.0], [0.0]), 0.0)
    def test_focal(self):
        self.assertGreater(focal_loss([0.5], [1.0]), 0.0)
    def test_triplet(self):
        self.assertGreaterEqual(triplet_loss([0.0], [1.0], [-1.0]), 0.0)
    def test_kl(self):
        self.assertAlmostEqual(kl_divergence([0.5, 0.5], [0.5, 0.5]), 0.0)
