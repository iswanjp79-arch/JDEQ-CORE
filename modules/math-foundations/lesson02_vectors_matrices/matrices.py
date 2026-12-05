import math
import sys
import json
import importlib.util
import argparse

class Vector:
    def __init__(self, data):
        if not isinstance(data, (list, tuple)):
            raise TypeError("Vector data must be a list or tuple.")
        self.data = [float(x) for x in data]

    def __repr__(self):
        return f"Vector({self.data})"

    def __eq__(self, other):
        if not isinstance(other, Vector): return False
        return len(self) == len(other) and all(a == b for a, b in zip(self.data, other.data))

    def __len__(self):
        return len(self.data)

    def __add__(self, other):
        if len(self) != len(other): raise ValueError("Vector dimensions must match for addition.")
        return Vector([a + b for a, b in zip(self.data, other.data)])

    def __sub__(self, other):
        if len(self) != len(other): raise ValueError("Vector dimensions must match for subtraction.")
        return Vector([a - b for a, b in zip(self.data, other.data)])

    def __mul__(self, scalar):
        if not isinstance(scalar, (int, float)): raise TypeError("Can only multiply by scalar.")
        return Vector([x * scalar for x in self.data])

    def __rmul__(self, scalar):
        return self.__mul__(scalar)

    def dot(self, other):
        if len(self) != len(other): raise ValueError("Vector dimensions must match for dot product.")
        return sum(a * b for a, b in zip(self.data, other.data))

    def magnitude(self):
        return math.sqrt(sum(x**2 for x in self.data))

class Matrix:
    def __init__(self, data):
        if not isinstance(data, list) or not all(isinstance(row, list) for row in data):
            raise TypeError("Matrix data must be a list of lists.")
        if not data or not data[0]:
            raise ValueError("Matrix cannot be empty.")
        self._rows_count = len(data)
        self._cols_count = len(data[0])
        if any(len(row) != self._cols_count for row in data):
            raise ValueError("All rows must have the same number of columns.")
        self._data = [[float(x) for x in row] for row in data]

    @property
    def shape(self):
        return (self._rows_count, self._cols_count)

    @property
    def rows(self):
        return [row[:] for row in self._data]

    def __repr__(self):
        return f"Matrix({self._data})"

    def __eq__(self, other):
        if not isinstance(other, Matrix): return False
        return self.shape == other.shape and self._data == other._data

    @classmethod
    def identity(cls, n):
        return cls([[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)])

    @classmethod
    def zeros(cls, rows, cols):
        return cls([[0.0] * cols for _ in range(rows)])

    def __add__(self, other):
        if self.shape != other.shape: raise ValueError("Matrix shapes must match for addition.")
        return Matrix([[self._data[i][j] + other._data[i][j] for j in range(self._cols_count)] for i in range(self._rows_count)])

    def __sub__(self, other):
        if self.shape != other.shape: raise ValueError("Matrix shapes must match for subtraction.")
        return Matrix([[self._data[i][j] - other._data[i][j] for j in range(self._cols_count)] for i in range(self._rows_count)])

    def scalar_multiply(self, scalar):
        return Matrix([[x * scalar for x in row] for row in self._data])

    def element_wise_multiply(self, other):
        if self.shape != other.shape: raise ValueError("Matrix shapes must match for Hadamard product.")
        return Matrix([[self._data[i][j] * other._data[i][j] for j in range(self._cols_count)] for i in range(self._rows_count)])

    def matmul(self, other):
        if self._cols_count != other._rows_count:
            raise ValueError(f"Dimension mismatch for matmul: {self.shape} @ {other.shape}")
        result = Matrix.zeros(self._rows_count, other._cols_count)
        for i in range(self._rows_count):
            for j in range(other._cols_count):
                result._data[i][j] = sum(self._data[i][k] * other._data[k][j] for k in range(self._cols_count))
        return result

    def __matmul__(self, other):
        return self.matmul(other)

    def transpose(self):
        return Matrix([[self._data[j][i] for j in range(self._rows_count)] for i in range(self._cols_count)])

    def determinant(self):
        if self._rows_count != self._cols_count:
            raise ValueError("Determinant requires a square matrix.")
        n = self._rows_count
        if n == 1: return self._data[0][0]
        if n == 2: return self._data[0][0] * self._data[1][1] - self._data[0][1] * self._data[1][0]
        
        det = 0.0
        for c in range(n):
            submatrix = Matrix([[self._data[r][col] for col in range(n) if col != c] for r in range(1, n)])
            det += ((-1) ** c) * self._data[0][c] * submatrix.determinant()
        return det

    def inverse_2x2(self):
        if self.shape != (2, 2): raise ValueError("Matrix must be 2x2.")
        det = self.determinant()
        if abs(det) < 1e-12: raise ValueError("Matrix is singular and cannot be inverted")
        return Matrix([
            [self._data[1][1] / det, -self._data[0][1] / det],
            [-self._data[1][0] / det, self._data[0][0] / det]
        ])

    def inverse_3x3(self):
        if self.shape != (3, 3): raise ValueError("Matrix must be 3x3.")
        det = self.determinant()
        if abs(det) < 1e-12: raise ValueError("Matrix is singular and cannot be inverted")
        
        adj = Matrix.zeros(3, 3)
        for i in range(3):
            for j in range(3):
                submatrix = Matrix([[self._data[r][c] for c in range(3) if c != i] for r in range(3) if r != j])
                cofactor = ((-1) ** (i + j)) * submatrix.determinant()
                adj._data[j][i] = cofactor
                
        return adj.scalar_multiply(1.0 / det)

def relu(m):
    return Matrix([[max(0.0, x) for x in row] for row in m._data])

def add_bias_broadcast(Z, b):
    if not isinstance(b, Vector): raise TypeError("Bias must be a Vector.")
    if Z.shape[0] != len(b): raise ValueError("Bias length must match matrix rows.")
    return Matrix([[Z._data[i][j] + b.data[i] for j in range(Z.shape[1])] for i in range(Z.shape[0])])

def dense_forward(W, X, b, activate_relu=True):
    Z = W @ X
    Z_b = add_bias_broadcast(Z, b)
    return relu(Z_b) if activate_relu else Z_b

def two_layer_forward(X, W1, b1, W2, b2):
    A1 = dense_forward(W1, X, b1, True)
    return dense_forward(W2, A1, b2, False)

def rotation_matrix_2d(theta_rad):
    c, s = math.cos(theta_rad), math.sin(theta_rad)
    return Matrix([[c, -s], [s, c]])

def truss_2d_stiffness_matrix(E, A, L, theta_rad):
    c, s = math.cos(theta_rad), math.sin(theta_rad)
    k = (E * A) / L
    return Matrix([
        [c**2, c*s, -c**2, -c*s],
        [c*s, s**2, -c*s, -s**2],
        [-c**2, -c*s, c**2, c*s],
        [-c*s, -s**2, c*s, s**2]
    ]).scalar_multiply(k)

def self_test():
    try:
        v1 = Vector([1, 2, 3])
        v2 = Vector([4, 5, 6])
        assert v1 + v2 == Vector([5, 7, 9])
        assert v1.dot(v2) == 32.0
        assert abs(v1.magnitude() - math.sqrt(14)) < 1e-9

        m1 = Matrix([[1, 2], [3, 4]])
        assert m1.determinant() == -2.0
        inv = m1.inverse_2x2()
        assert (m1 @ inv).shape == (2, 2)
        assert abs((m1 @ inv)._data[0][0] - 1.0) < 1e-9

        m2 = Matrix([[2, 1, 0], [1, 3, 1], [0, 1, 2]])
        inv2 = m2.inverse_3x3()
        assert abs((m2 @ inv2)._data[1][1] - 1.0) < 1e-9

        try:
            Matrix([[1, 2], [2, 4]]).inverse_2x2()
            raise AssertionError("Expected ValueError for singular matrix")
        except ValueError as e:
            if "singular" not in str(e): raise

        R = rotation_matrix_2d(math.pi / 4)
        RtR = R.transpose() @ R
        assert abs(RtR._data[0][0] - 1.0) < 1e-9

        K = truss_2d_stiffness_matrix(200e9, 0.01, 2.0, math.pi / 6)
        assert K.shape == (4, 4)
        assert abs(K._data[0][1] - K._data[1][0]) < 1e-9

        X = Matrix([[1, 2], [3, 4], [5, 6]])
        W1 = Matrix([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6], [0.7, 0.8, 0.9], [0.1, 0.1, 0.1]])
        b1 = Vector([0.1, 0.2, 0.3, 0.4])
        W2 = Matrix([[0.1, 0.2, 0.3, 0.4], [0.5, 0.6, 0.7, 0.8]])
        b2 = Vector([0.1, 0.2])
        out = two_layer_forward(X, W1, b1, W2, b2)
        assert out.shape == (2, 2)

        if importlib.util.find_spec("numpy") is not None:
            import numpy as np
            np_m1 = np.array(m1.rows)
            assert np.allclose(m1.determinant(), np.linalg.det(np_m1))
        else:
            print("SKIPPED_OPTIONAL_LIB_NOT_INSTALLED: numpy")

        print("All self-tests passed successfully.")
        sys.exit(0)
    except Exception as e:
        print(f"Self-test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        print("Use --self-test to run verification.")