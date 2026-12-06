import unittest
import numpy as np
import sys
from pathlib import Path

CODE_DIR = Path(__file__).resolve().parents[1] / 'phases' / '01-math-foundations' / '11-singular-value-decomposition' / 'code'
sys.path.insert(0, str(CODE_DIR))
from svd import _validate_matrix, power_iteration_svd, truncated_svd, reconstruct_svd, compression_metrics, pseudoinverse_svd, least_squares_svd, pca_from_svd, lsa_project

class TestSVD(unittest.TestCase):
    def setUp(self):
        np.random.seed(42)
        self.A = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])

    def test_orthogonality(self):
        U, S, Vt = power_iteration_svd(self.A, k=2)
        np.testing.assert_allclose(U.T @ U, np.eye(2), atol=1e-5)
        np.testing.assert_allclose(Vt @ Vt.T, np.eye(2), atol=1e-5)

    def test_reconstruction(self):
        U, S, Vt = power_iteration_svd(self.A, k=2)
        A_rec = reconstruct_svd(U, S, Vt)
        np.testing.assert_allclose(A_rec, self.A, atol=1e-5)

    def test_compression_metrics(self):
        A_large = np.random.rand(10, 10)
        U, S, Vt = power_iteration_svd(A_large, k=2)
        A_rec = reconstruct_svd(U, S, Vt)
        metrics = compression_metrics(A_large, A_rec, k=2)
        self.assertGreater(metrics['compression_ratio'], 1.0)

    def test_moore_penrose(self):
        A = self.A
        A_pinv = pseudoinverse_svd(A, k=2)
        np.testing.assert_allclose(A @ A_pinv @ A, A, atol=1e-5)
        np.testing.assert_allclose(A_pinv @ A @ A_pinv, A_pinv, atol=1e-5)
        np.testing.assert_allclose((A @ A_pinv).T, A @ A_pinv, atol=1e-5)
        np.testing.assert_allclose((A_pinv @ A).T, A_pinv @ A, atol=1e-5)

    def test_least_squares(self):
        b = np.array([1.0, 2.0, 3.0])
        x = least_squares_svd(self.A, b, k=2)
        x_ref, _, _, _ = np.linalg.lstsq(self.A, b, rcond=None)
        np.testing.assert_allclose(x, x_ref, atol=1e-5)

    def test_pca(self):
        U, S, Vt, mean = pca_from_svd(self.A, k=1)
        self.assertEqual(U.shape, (3, 1))
        self.assertEqual(S.shape, (1,))
        self.assertEqual(Vt.shape, (1, 2))
        self.assertEqual(mean.shape, (2,))

    def test_lsa(self):
        docs = np.array([[1.0, 0.0, 1.0], [0.0, 1.0, 1.0]])
        proj = lsa_project(docs, k=1)
        self.assertEqual(proj.shape, (2, 1))

    def test_edge_cases(self):
        with self.assertRaises(ValueError):
            _validate_matrix(np.array([]))
        with self.assertRaises(ValueError):
            _validate_matrix(np.array([1.0, 2.0]))
        with self.assertRaises(ValueError):
            _validate_matrix(np.array([[1.0, np.nan], [2.0, 3.0]]))
        with self.assertRaises(ValueError):
            _validate_matrix(np.array([[1.0, np.inf], [2.0, 3.0]]))
        
        zero_mat = np.zeros((3, 3))
        U, S, Vt = power_iteration_svd(zero_mat, k=2)
        self.assertEqual(S[0], 0.0)

        rank_def = np.array([[1.0, 1.0], [1.0, 1.0]])
        U, S, Vt = power_iteration_svd(rank_def, k=2)
        self.assertAlmostEqual(S[1], 0.0, places=5)

    def test_non_convergence(self):
        with self.assertRaises(RuntimeError):
            power_iteration_svd(self.A, k=1, max_iter=1)

if __name__ == '__main__':
    unittest.main()