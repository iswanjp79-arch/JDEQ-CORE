"""Deterministic, dependency-free linear algebra teaching engine."""
from __future__ import annotations
import argparse
import math
import unittest
from collections.abc import Iterable, Sequence
from typing import TypeAlias

Number: TypeAlias = int | float
Rows: TypeAlias = Sequence[Sequence[Number]]
DEFAULT_REL_TOL = 1e-12

def _as_finite_float(value: Number, *, context: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{context} must contain real numeric values")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{context} must contain only finite values")
    return result

class Vector:
    __slots__ = ("components",)
    def __init__(self, components: Iterable[Number]):
        values = tuple(_as_finite_float(v, context="Vector") for v in components)
        if not values:
            raise ValueError("Vector must contain at least one component")
        self.components = values
    @property
    def dim(self) -> int:
        return len(self.components)
    def __len__(self) -> int:
        return self.dim
    def __iter__(self):
        return iter(self.components)
    def __getitem__(self, index: int) -> float:
        return self.components[index]
    def _check_compatible(self, other: Vector) -> None:
        if not isinstance(other, Vector):
            raise TypeError("operation requires another Vector")
        if self.dim != other.dim:
            raise ValueError(f"vector dimension mismatch: {self.dim} != {other.dim}")
    def __add__(self, other: Vector) -> Vector:
        self._check_compatible(other)
        return Vector(a + b for a, b in zip(self, other, strict=True))
    def __sub__(self, other: Vector) -> Vector:
        self._check_compatible(other)
        return Vector(a - b for a, b in zip(self, other, strict=True))
    def __mul__(self, scalar: Number) -> Vector:
        factor = _as_finite_float(scalar, context="scalar")
        return Vector(factor * value for value in self)
    def __rmul__(self, scalar: Number) -> Vector:
        return self * scalar
    def __truediv__(self, scalar: Number) -> Vector:
        divisor = _as_finite_float(scalar, context="scalar")
        if divisor == 0.0:
            raise ZeroDivisionError("cannot divide a Vector by zero")
        return Vector(value / divisor for value in self)
    def dot(self, other: Vector) -> float:
        self._check_compatible(other)
        return math.fsum(a * b for a, b in zip(self, other, strict=True))
    def magnitude(self) -> float:
        return math.sqrt(math.fsum(value * value for value in self))
    def normalize(self, *, tol: float = DEFAULT_REL_TOL) -> Vector:
        mag = self.magnitude()
        if mag <= tol:
            raise ValueError("cannot normalize a zero or near-zero vector")
        return self / mag
    def cosine_similarity(self, other: Vector, *, tol: float = DEFAULT_REL_TOL) -> float:
        denom = self.magnitude() * other.magnitude()
        if denom <= tol:
            raise ValueError("cosine similarity is undefined for a zero or near-zero vector")
        cosine = self.dot(other) / denom
        return max(-1.0, min(1.0, cosine))
    def angle_between(self, other: Vector, *, degrees: bool = True) -> float:
        cosine = self.cosine_similarity(other)
        angle = math.acos(cosine)
        return math.degrees(angle) if degrees else angle
    def __repr__(self) -> str:
        return f"Vector({list(self.components)!r})"

class Matrix:
    __slots__ = ("rows", "shape")
    def __init__(self, rows: Rows):
        materialized = [
            [_as_finite_float(value, context="Matrix") for value in row]
            for row in rows
        ]
        if not materialized or not materialized[0]:
            raise ValueError("Matrix must have at least one row and one column")
        width = len(materialized[0])
        if any(len(row) != width for row in materialized):
            raise ValueError("Matrix rows must all have the same length")
        self.rows = tuple(tuple(row) for row in materialized)
        self.shape = (len(materialized), width)
    @property
    def nrows(self) -> int:
        return self.shape[0]
    @property
    def ncols(self) -> int:
        return self.shape[1]
    def __getitem__(self, index: int) -> tuple[float, ...]:
        return self.rows[index]
    def __iter__(self):
        return iter(self.rows)
    def transpose(self) -> Matrix:
        return Matrix(zip(*self.rows, strict=True))
    @property
    def T(self) -> Matrix:
        return self.transpose()
    def __matmul__(self, other: Matrix | Vector) -> Matrix | Vector:
        if isinstance(other, Vector):
            if self.ncols != other.dim:
                raise ValueError(
                    f"matrix-vector shape mismatch: {self.shape} @ ({other.dim},)"
                )
            return Vector(
                math.fsum(a * b for a, b in zip(row, other, strict=True))
                for row in self.rows
            )
        if isinstance(other, Matrix):
            if self.ncols != other.nrows:
                raise ValueError(
                    f"matrix multiplication shape mismatch: {self.shape} @ {other.shape}"
                )
            other_t = other.transpose()
            return Matrix(
                [
                    math.fsum(a * b for a, b in zip(row, col, strict=True))
                    for col in other_t.rows
                ]
                for row in self.rows
            )
        return NotImplemented
    def __repr__(self) -> str:
        return f"Matrix({[list(row) for row in self.rows]!r})"
    def to_lists(self) -> list[list[float]]:
        return [list(row) for row in self.rows]

def _relative_threshold(matrix: Matrix, tol: float | None) -> float:
    if tol is None:
        tol = DEFAULT_REL_TOL
    if not math.isfinite(tol) or tol < 0:
        raise ValueError("tol must be a finite non-negative number")
    scale = max((abs(value) for row in matrix for value in row), default=0.0)
    return tol * scale

def rref(matrix: Matrix | Rows, *, tol: float | None = None) -> tuple[Matrix, tuple[int, ...]]:
    source = matrix if isinstance(matrix, Matrix) else Matrix(matrix)
    data = source.to_lists()
    row_count, col_count = source.shape
    threshold = _relative_threshold(source, tol)
    pivot_columns: list[int] = []
    pivot_row = 0
    for col in range(col_count):
        if pivot_row >= row_count:
            break
        best_row = max(range(pivot_row, row_count), key=lambda r: abs(data[r][col]))
        pivot_value = data[best_row][col]
        if abs(pivot_value) <= threshold:
            continue
        data[pivot_row], data[best_row] = data[best_row], data[pivot_row]
        pivot_value = data[pivot_row][col]
        data[pivot_row] = [value / pivot_value for value in data[pivot_row]]
        for row_index in range(row_count):
            if row_index == pivot_row:
                continue
            factor = data[row_index][col]
            if abs(factor) > threshold:
                data[row_index] = [
                    current - factor * pivot
                    for current, pivot in zip(data[row_index], data[pivot_row], strict=True)
                ]
        pivot_columns.append(col)
        pivot_row += 1
    data = [
        [0.0 if abs(value) <= threshold else value for value in row]
        for row in data
    ]
    return Matrix(data), tuple(pivot_columns)

def rank(matrix: Matrix | Rows, *, tol: float | None = None) -> int:
    _, pivots = rref(matrix, tol=tol)
    return len(pivots)

def _vectors_as_columns(vectors: Sequence[Vector]) -> Matrix:
    if not vectors:
        raise ValueError("at least one vector is required")
    dimension = vectors[0].dim
    if any(vector.dim != dimension for vector in vectors):
        raise ValueError("all vectors must have the same dimension")
    return Matrix(
        [[vectors[col][row] for col in range(len(vectors))] for row in range(dimension)]
    )

def is_linearly_independent(vectors: Sequence[Vector], *, tol: float | None = None) -> bool:
    if not vectors:
        return True
    return rank(_vectors_as_columns(vectors), tol=tol) == len(vectors)

def column_basis(matrix: Matrix | Rows, *, tol: float | None = None) -> tuple[Vector, ...]:
    source = matrix if isinstance(matrix, Matrix) else Matrix(matrix)
    _, pivots = rref(source, tol=tol)
    return tuple(Vector(source.rows[row][col] for row in range(source.nrows)) for col in pivots)

def project(a: Vector, b: Vector, *, tol: float = DEFAULT_REL_TOL) -> Vector:
    a._check_compatible(b)
    denom = b.dot(b)
    if denom <= tol * tol:
        raise ValueError("cannot project onto a zero or near-zero vector")
    return (a.dot(b) / denom) * b

def gram_schmidt(
    vectors: Sequence[Vector],
    *,
    tol: float = 1e-9,
    reorthogonalize: bool = True,
    drop_dependent: bool = False,
) -> tuple[Vector, ...]:
    if tol <= 0 or not math.isfinite(tol):
        raise ValueError("tol must be finite and positive")
    basis: list[Vector] = []
    for index, vector in enumerate(vectors):
        residual = vector
        original_norm = vector.magnitude()
        threshold = tol * original_norm
        for _ in range(2 if reorthogonalize else 1):
            for basis_vector in basis:
                residual = residual - project(residual, basis_vector, tol=tol * 0.1)
        residual_norm = residual.magnitude()
        if original_norm == 0.0 or residual_norm <= threshold:
            if drop_dependent:
                continue
            raise ValueError(f"input vector {index} is zero or linearly dependent")
        basis.append(residual / residual_norm)
    return tuple(basis)

def qr_decomposition(matrix: Matrix | Rows, *, tol: float = DEFAULT_REL_TOL) -> tuple[Matrix, Matrix]:
    source = matrix if isinstance(matrix, Matrix) else Matrix(matrix)
    m, n = source.shape
    if m < n:
        raise ValueError("thin QR requires rows >= columns")
    columns = [Vector(source.rows[row][col] for row in range(m)) for col in range(n)]
    q_columns = gram_schmidt(columns, tol=tol, reorthogonalize=True)
    q = Matrix([[q_columns[col][row] for col in range(n)] for row in range(m)])
    qt_a = q.T @ source
    assert isinstance(qt_a, Matrix)
    return q, qt_a

def orthonormality_error(vectors: Sequence[Vector]) -> float:
    if not vectors:
        return 0.0
    error = 0.0
    for i, vector in enumerate(vectors):
        error = max(error, abs(vector.magnitude() - 1.0))
        for j in range(i):
            error = max(error, abs(vector.dot(vectors[j])))
    return error

def attention_scores(queries: Matrix, keys: Matrix, *, scale: bool = True) -> Matrix:
    if queries.ncols != keys.ncols:
        raise ValueError("query and key feature dimensions must match")
    result = queries @ keys.T
    assert isinstance(result, Matrix)
    factor = 1.0 / math.sqrt(queries.ncols) if scale else 1.0
    return Matrix([[factor * value for value in row] for row in result.rows])

def lora_delta(b: Matrix, a: Matrix) -> Matrix:
    result = b @ a
    assert isinstance(result, Matrix)
    return result

def lora_parameter_counts(output_dim: int, input_dim: int, rank_value: int) -> dict[str, int | float]:
    if min(output_dim, input_dim, rank_value) < 1:
        raise ValueError("LoRA dimensions and rank must be positive integers")
    full = output_dim * input_dim
    low_rank = output_dim * rank_value + rank_value * input_dim
    return {
        "full_parameters": full,
        "lora_parameters": low_rank,
        "parameter_reduction": full - low_rank,
        "compression_ratio": full / low_rank,
    }

def symmetric_eigen_2x2(matrix: Matrix | Rows) -> tuple[tuple[float, Vector], tuple[float, Vector]]:
    source = matrix if isinstance(matrix, Matrix) else Matrix(matrix)
    if source.shape != (2, 2):
        raise ValueError("symmetric_eigen_2x2 requires a 2x2 matrix")
    a, b = source[0]
    c, d = source[1]
    scale = max(abs(a), abs(b), abs(c), abs(d), 1.0)
    if abs(b - c) > DEFAULT_REL_TOL * scale:
        raise ValueError("matrix must be symmetric within the configured tolerance")
    offdiag = 0.5 * (b + c)
    center = 0.5 * (a + d)
    radius = math.sqrt((0.5 * (a - d)) ** 2 + offdiag**2)
    lambda_1, lambda_2 = center + radius, center - radius
    if abs(offdiag) > DEFAULT_REL_TOL * scale:
        vector_1 = Vector([offdiag, lambda_1 - a]).normalize()
    elif a >= d:
        vector_1 = Vector([1.0, 0.0])
    else:
        vector_1 = Vector([0.0, 1.0])
    vector_2 = Vector([-vector_1[1], vector_1[0]])
    return (lambda_1, vector_1), (lambda_2, vector_2)

def _demo() -> None:
    a = Vector([3, 4])
    b = Vector([1, 0])
    matrix = Matrix([[0, -1], [1, 0]])
    rotated = matrix @ a
    assert isinstance(rotated, Vector)
    projection = project(a, b)
    eigenpairs = symmetric_eigen_2x2([[2.0, 0.8], [0.8, 1.0]])
    lora_counts = lora_parameter_counts(4096, 4096, 16)
    print(f"vector={a}")
    print(f"rotation_90={rotated}")
    print(f"projection={projection}")
    print(f"rank([[1,2],[2,4]])={rank([[1, 2], [2, 4]])}")
    print(f"eigenvalues={[round(item[0], 6) for item in eigenpairs]}")
    print(f"lora_parameters={lora_counts['lora_parameters']}")

class LinearAlgebraEngineTests(unittest.TestCase):
    def test_vector_operations_and_dimensions(self):
        a, b = Vector([1, 2, 3]), Vector([4, 5, 6])
        self.assertEqual((a + b).components, (5.0, 7.0, 9.0))
        self.assertEqual((b - a).components, (3.0, 3.0, 3.0))
        self.assertEqual(a.dot(b), 32.0)
        self.assertAlmostEqual(a.magnitude(), math.sqrt(14))
        self.assertAlmostEqual(Vector([3, 4]).normalize().magnitude(), 1.0, places=12)
        self.assertAlmostEqual(Vector([1, 0]).cosine_similarity(Vector([0, 1])), 0.0, places=12)
        self.assertAlmostEqual(a.angle_between(Vector([1, 0, 0])), math.degrees(math.acos(1 / math.sqrt(14))))
        with self.assertRaises(ValueError):
            _ = a + Vector([1, 2])
    def test_matrix_products_and_rotation(self):
        rotation = Matrix([[0, -1], [1, 0]])
        result = rotation @ Vector([3, 1])
        self.assertEqual(result.components, (-1.0, 3.0))
        scale = Matrix([[2, 0], [0, 3]]) @ Vector([1, 1])
        self.assertEqual(scale.components, (2.0, 3.0))
        product = Matrix([[1, 2], [3, 4]]) @ Matrix([[2, 0], [1, 2]])
        self.assertEqual(product.to_lists(), [[4.0, 4.0], [10.0, 8.0]])
        with self.assertRaises(ValueError):
            _ = rotation @ Vector([1, 2, 3])
    def test_rref_rank_and_independence(self):
        vectors = [Vector([1, 0, 0]), Vector([0, 1, 0]), Vector([2, 1, 0])]
        self.assertFalse(is_linearly_independent(vectors))
        self.assertEqual(rank([[1, 2], [2, 4]]), 1)
        _, pivots = rref([[1, 2, 3], [2, 4, 6]])
        self.assertEqual(pivots, (0,))
        basis_columns = column_basis([[1, 2, 3], [2, 4, 6]])
        self.assertEqual(len(basis_columns), 1)
    def test_projection_and_gram_schmidt(self):
        source = Vector([3, 4])
        direction = Vector([1, 0])
        projected = project(source, direction)
        residual = source - projected
        self.assertEqual(projected.components, (3.0, 0.0))
        self.assertAlmostEqual(residual.dot(direction), 0.0, places=12)
        basis = gram_schmidt([Vector([1, 0, 0]), Vector([1, 1, 0]), Vector([1, 1, 1])])
        self.assertEqual(len(basis), 3)
        self.assertLessEqual(orthonormality_error(basis), 1e-9)
        with self.assertRaises(ValueError):
            gram_schmidt([Vector([1, 0]), Vector([2, 0])])
    def test_qr_reconstruction_and_orthogonality(self):
        source = Matrix([[1, 1], [1, 0], [0, 1]])
        q, r = qr_decomposition(source)
        reconstructed = q @ r
        self.assertIsInstance(reconstructed, Matrix)
        for row_a, row_b in zip(reconstructed.rows, source.rows, strict=True):
            for a, b in zip(row_a, row_b, strict=True):
                self.assertAlmostEqual(a, b, places=9)
        qtq = q.T @ q
        self.assertIsInstance(qtq, Matrix)
        self.assertAlmostEqual(qtq[0][0], 1.0, places=9)
        self.assertAlmostEqual(qtq[1][1], 1.0, places=9)
        self.assertAlmostEqual(qtq[0][1], 0.0, places=9)
    def test_attention_lora_and_eigenpairs(self):
        q = Matrix([[1, 0], [0, 1]])
        k = Matrix([[1, 0], [1, 1]])
        scores = attention_scores(q, k)
        self.assertEqual(scores.shape, (2, 2))
        delta = lora_delta(Matrix([[1, 0], [0, 1]]), Matrix([[2, 3], [4, 5]]))
        self.assertEqual(delta.to_lists(), [[2.0, 3.0], [4.0, 5.0]])
        self.assertEqual(lora_parameter_counts(4096, 4096, 16)["lora_parameters"], 131072)
        eigenpairs = symmetric_eigen_2x2([[2.0, 0.8], [0.8, 1.0]])
        source_matrix = Matrix([[2.0, 0.8], [0.8, 1.0]])
        self.assertAlmostEqual(eigenpairs[0][0], 2.4433981132056606, places=9)
        self.assertAlmostEqual(eigenpairs[1][0], 0.5566018867943394, places=9)
        for eigenvalue, eigenvector in eigenpairs:
            lhs = source_matrix @ eigenvector
            rhs = eigenvalue * eigenvector
            self.assertIsInstance(lhs, Vector)
            self.assertLess((lhs - rhs).magnitude(), 1e-9)
        self.assertAlmostEqual(eigenpairs[0][1].dot(eigenpairs[1][1]), 0.0, places=9)
    def test_invalid_numeric_inputs(self):
        with self.assertRaises(ValueError):
            Vector([1.0, float("nan")])
        with self.assertRaises(ValueError):
            Matrix([[1, 2], [3]])
        with self.assertRaises(ValueError):
            project(Vector([1, 2]), Vector([0, 0]))

def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run deterministic unit tests")
    parser.add_argument("--demo", action="store_true", help="run the deterministic demonstration")
    args = parser.parse_args(argv)
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(LinearAlgebraEngineTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    if args.demo:
        _demo()
        return 0
    parser.print_help()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
