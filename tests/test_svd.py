import unittest
import math
import sys
import os
import random

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../phases/01-math-foundations/11-singular-value-decomposition/code')))

from svd import (
    transpose, matmul, matvec, vec_norm, dot, normalize,
    power_iteration, svd_from_scratch, truncated_low_rank,
    image_compression_metrics, denoise_signal, pseudoinverse, pca_link
)


def close(a, b, tol=1e-6):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < tol
    if len(a) != len(b):
        return False
    if a and isinstance(a[0], (list, tuple)):
        return all(close(a[i], b[i], tol) for i in range(len(a)))
    return all(abs(x - y) < tol for x, y in zip(a, b))


class TestSVD(unittest.TestCase):
    def test_transpose(self):
        A = [[1, 2, 3], [4, 5, 6]]
        self.assertEqual(transpose(A), [[1, 4], [2, 5], [3, 6]])

    def test_matmul(self):
        self.assertEqual(matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]), [[19, 22], [43, 50]])

    def test_matvec(self):
        self.assertEqual(matvec([[1, 2], [3, 4]], [1, 1]), [3, 7])

    def test_vec_norm(self):
        self.assertAlmostEqual(vec_norm([3, 4]), 5.0, places=9)

    def test_dot(self):
        self.assertAlmostEqual(dot([1, 2, 3], [4, 5, 6]), 32.0, places=9)

    def test_normalize(self):
        v = normalize([3, 4])
        self.assertAlmostEqual(vec_norm(v), 1.0, places=9)

    def test_power_iteration_identity(self):
        A = [[1.0, 0.0], [0.0, 1.0]]
        u, s, v = power_iteration(A)
        self.assertAlmostEqual(s, 1.0, places=6)

    def test_power_iteration_diagonal(self):
        A = [[3.0, 0.0], [0.0, 2.0]]
        u, s, v = power_iteration(A)
        self.assertAlmostEqual(s, 3.0, places=6)

    def test_svd_identity(self):
        U, S, V = svd_from_scratch([[1.0, 0.0], [0.0, 1.0]])
        for s in S:
            self.assertAlmostEqual(s, 1.0, places=6)

    def test_svd_diagonal(self):
        U, S, V = svd_from_scratch([[3.0, 0.0], [0.0, 2.0]])
        self.assertAlmostEqual(S[0], 3.0, places=6)
        self.assertAlmostEqual(S[1], 2.0, places=6)

    def test_svd_square_reconstruction(self):
        A = [[1.0, 2.0], [3.0, 4.0]]
        U, S, V = svd_from_scratch(A)
        A_rec = truncated_low_rank(U, S, V, len(S))
        self.assertTrue(close(A, A_rec, tol=1e-5))

    def test_svd_orthogonality_U(self):
        A = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 10.0]]
        U, S, V = svd_from_scratch(A)
        k = min(len(A), len(A[0]))
        for i in range(k):
            for j in range(k):
                v = sum(U[r][i] * U[r][j] for r in range(len(A)))
                expected = 1.0 if i == j else 0.0
                self.assertAlmostEqual(v, expected, places=4)

    def test_svd_orthogonality_V(self):
        A = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        U, S, V = svd_from_scratch(A)
        k = min(len(A), len(A[0]))
        for i in range(k):
            for j in range(k):
                v = sum(V[r][i] * V[r][j] for r in range(len(A[0])))
                expected = 1.0 if i == j else 0.0
                self.assertAlmostEqual(v, expected, places=4)

    def test_svd_descending_order(self):
        A = [[5.0, 4.0], [3.0, 2.0]]
        U, S, V = svd_from_scratch(A)
        for i in range(len(S) - 1):
            self.assertGreaterEqual(S[i] + 1e-9, S[i + 1])

    def test_svd_rank_deficient(self):
        A = [[1.0, 2.0], [2.0, 4.0]]
        U, S, V = svd_from_scratch(A)
        self.assertLess(S[1], 1e-5)

    def test_truncated_low_rank_shape(self):
        A = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 10.0]]
        U, S, V = svd_from_scratch(A)
        A_1 = truncated_low_rank(U, S, V, 1)
        self.assertEqual(len(A_1), 3)
        self.assertEqual(len(A_1[0]), 3)

    def test_image_compression_ratio(self):
        A = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 10.0]]
        ratio, err = image_compression_metrics(A, 1)
        self.assertGreater(ratio, 0.0)
        self.assertGreaterEqual(err, 0.0)

    def test_image_compression_error_monotonic(self):
        A = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        _, err1 = image_compression_metrics(A, 1)
        _, err2 = image_compression_metrics(A, 2)
        self.assertLess(err2, err1)

    def test_denoise_signal_length(self):
        sig = [1.0, 2.0, 3.0, 4.0, 5.0, 4.0, 3.0, 2.0]
        out = denoise_signal(sig, 1)
        self.assertEqual(len(out), len(sig))

    def test_pseudoinverse_identity(self):
        U, S, V = svd_from_scratch([[1.0, 0.0], [0.0, 1.0]])
        A_plus = pseudoinverse(U, S, V)
        self.assertTrue(close([[1.0, 0.0], [0.0, 1.0]], A_plus, tol=1e-5))

    def test_pca_link_shape(self):
        X = [[1.0, 0.1], [2.0, 0.2], [3.0, 0.3], [4.0, 0.4], [5.0, 0.5]]
        comps, explained = pca_link(X, 1)
        self.assertEqual(len(comps), 2)
        self.assertEqual(len(explained), 1)
        self.assertGreater(explained[0], 0)


if __name__ == '__main__':
    unittest.main()
