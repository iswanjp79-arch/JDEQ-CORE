import unittest
import math
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../phases/01-math-foundations/11-singular-value-decomposition/code')))

from svd import (
    svd, transpose, matmul, matvec, vec_norm, dot, normalize,
    reconstruct, truncated_svd, relative_frobenius_error,
    pseudoinverse, least_squares, pca, noise_reduction_demo,
    image_compression_demo
)


def close(a, b, tol=1e-6):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) < tol
    if len(a) != len(b): return False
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

    def test_svd_identity(self):
        U, S, V = svd([[1.0, 0.0], [0.0, 1.0]])
        for s in S: self.assertAlmostEqual(s, 1.0, places=6)

    def test_svd_diagonal(self):
        U, S, V = svd([[3.0, 0.0], [0.0, 2.0]])
        self.assertAlmostEqual(S[0], 3.0, places=6)
        self.assertAlmostEqual(S[1], 2.0, places=6)

    def test_svd_square_reconstruction(self):
        A = [[1.0, 2.0], [3.0, 4.0]]
        U, S, V = svd(A)
        self.assertTrue(close(A, reconstruct(U, S, V, len(S)), tol=1e-5))

    def test_svd_orthogonality_U(self):
        A = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 10.0]]
        U, S, V = svd(A)
        for i in range(3):
            for j in range(3):
                v = sum(U[r][i]*U[r][j] for r in range(3))
                expected = 1.0 if i == j else 0.0
                self.assertAlmostEqual(v, expected, places=4)

    def test_svd_orthogonality_V(self):
        A = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        U, S, V = svd(A)
        for i in range(2):
            for j in range(2):
                v = sum(V[r][i]*V[r][j] for r in range(2))
                expected = 1.0 if i == j else 0.0
                self.assertAlmostEqual(v, expected, places=4)

    def test_svd_descending_order(self):
        U, S, V = svd([[5.0, 4.0], [3.0, 2.0]])
        for i in range(len(S) - 1):
            self.assertGreaterEqual(S[i] + 1e-9, S[i + 1])

    def test_svd_rank_deficient(self):
        U, S, V = svd([[1.0, 2.0], [2.0, 4.0]])
        self.assertLess(S[1], 1e-5)

    def test_svd_zero_matrix(self):
        U, S, V = svd([[0.0, 0.0], [0.0, 0.0]])
        for s in S: self.assertAlmostEqual(s, 0.0, places=6)

    def test_svd_tall_matrix(self):
        U, S, V = svd([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, 2.0]])
        self.assertEqual(len(S), 2); self.assertEqual(len(U), 4); self.assertEqual(len(V), 2)

    def test_svd_wide_matrix(self):
        U, S, V = svd([[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0]])
        self.assertEqual(len(S), 2); self.assertEqual(len(U), 2); self.assertEqual(len(V), 4)

    def test_truncated_svd_rank_1(self):
        A = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 10.0]]
        A_1 = truncated_svd(A, 1)
        self.assertEqual(len(A_1), 3); self.assertEqual(len(A_1[0]), 3)

    def test_truncated_svd_error_decreases(self):
        A = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        e1 = relative_frobenius_error(A, truncated_svd(A, 1))
        e2 = relative_frobenius_error(A, truncated_svd(A, 2))
        self.assertLess(e2, e1)

    def test_reconstruction_exact(self):
        A = [[1.0, 2.0], [3.0, 4.0]]
        U, S, V = svd(A)
        self.assertLess(relative_frobenius_error(A, reconstruct(U, S, V, len(S))), 1e-5)

    def test_moore_penrose_A_A_plus_A(self):
        A = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        U, S, V = svd(A)
        Ap = pseudoinverse(U, S, V)
        self.assertTrue(close(A, matmul(matmul(A, Ap), A), tol=1e-4))

    def test_moore_penrose_A_plus_A_A_plus(self):
        A = [[1.0, 2.0], [3.0, 4.0]]
        U, S, V = svd(A)
        Ap = pseudoinverse(U, S, V)
        self.assertTrue(close(Ap, matmul(matmul(Ap, A), Ap), tol=1e-4))

    def test_least_squares(self):
        A = [[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]
        x = least_squares(A, [1.0, 2.0, 3.0])
        self.assertEqual(len(x), 2)

    def test_pca_equivalence(self):
        X = [[1.0, 0.1], [2.0, 0.2], [3.0, 0.3], [4.0, 0.4], [5.0, 0.5]]
        comps, ev = pca(X, 1)
        self.assertEqual(len(comps), 2)
        self.assertGreater(ev[0], 0)

    def test_noise_reduction(self):
        s = [1.0, 2.0, 3.0, 4.0, 5.0, 4.0, 3.0, 2.0]
        n = [1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0]
        d = noise_reduction_demo(s, n, 0.1)
        self.assertEqual(len(d), len(s))

    def test_image_compression(self):
        img = [[1.0, 2.0, 3.0, 4.0], [5.0, 6.0, 7.0, 8.0], [9.0, 10.0, 11.0, 12.0], [13.0, 14.0, 15.0, 16.0]]
        c = image_compression_demo(img, 1)
        self.assertEqual(len(c), 4); self.assertEqual(len(c[0]), 4)

    def test_pseudoinverse_identity(self):
        I = [[1.0, 0.0], [0.0, 1.0]]
        U, S, V = svd(I)
        self.assertTrue(close(I, pseudoinverse(U, S, V), tol=1e-5))

    def test_rank_2_reconstruction_3x3(self):
        A = [[1.0, 0.0, 0.0], [0.0, 2.0, 0.0], [0.0, 0.0, 3.0]]
        err = relative_frobenius_error(A, truncated_svd(A, 2))
        self.assertGreater(err, 0.01)


if __name__ == '__main__':
    unittest.main()
