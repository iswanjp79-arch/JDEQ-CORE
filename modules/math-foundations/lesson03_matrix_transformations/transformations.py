"""Lesson 03 - Matrix Transformations, Eigen Analysis & Geometric Operators.

Lineage import: Vector and Matrix are pulled from Lesson 02 via a dynamic
sys.path insertion based on this file's location. We do NOT redeclare them.
"""
import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

_PARENT = str(Path(__file__).resolve().parents[1])
if _PARENT not in sys.path:
    sys.path.insert(0, _PARENT)

from lesson02_vectors_matrices import Vector, Matrix  # noqa: E402


# ---------------------------------------------------------------------------
# Basic 2D transforms (column-vector convention: p' = M p)
# ---------------------------------------------------------------------------
def rotation_2d(theta):
    c, s = math.cos(theta), math.sin(theta)
    return Matrix([[c, -s], [s, c]])


def scaling_2d(sx, sy):
    return Matrix([[sx, 0.0], [0.0, sy]])


def shear_x_2d(k):
    return Matrix([[1.0, k], [0.0, 1.0]])


def shear_y_2d(k):
    return Matrix([[1.0, 0.0], [k, 1.0]])


def shear_2d(kx, ky):
    """Composed shear = shear_y_2d(ky) @ shear_x_2d(kx).

    NOTE: The single-step matrix [[1, kx], [ky, 1]] has det = 1 - kx*ky,
    which is not 1. The composed form below preserves det = 1.
    """
    return shear_y_2d(ky) @ shear_x_2d(kx)


def reflection_x_2d():
    return Matrix([[1.0, 0.0], [0.0, -1.0]])


def reflection_y_2d():
    return Matrix([[-1.0, 0.0], [0.0, 1.0]])


# ---------------------------------------------------------------------------
# Basic 3D rotations (right-handed, R^T R = I, det = 1)
# ---------------------------------------------------------------------------
def rotation_3d_x(theta):
    c, s = math.cos(theta), math.sin(theta)
    return Matrix([
        [1.0, 0.0, 0.0],
        [0.0,   c,  -s],
        [0.0,   s,   c],
    ])


def rotation_3d_y(theta):
    c, s = math.cos(theta), math.sin(theta)
    return Matrix([
        [  c, 0.0,   s],
        [0.0, 1.0, 0.0],
        [ -s, 0.0,   c],
    ])


def rotation_3d_z(theta):
    c, s = math.cos(theta), math.sin(theta)
    return Matrix([
        [  c,  -s, 0.0],
        [  s,   c, 0.0],
        [0.0, 0.0, 1.0],
    ])


# ---------------------------------------------------------------------------
# Point application
# ---------------------------------------------------------------------------
def transform_point(matrix, point):
    rows = matrix.rows
    n_rows = matrix.shape[0]
    n_cols = matrix.shape[1]
    if not isinstance(point, Vector):
        raise TypeError("point must be a Vector")
    if len(point) != n_cols:
        raise ValueError(
            "Dimension mismatch: matrix has %d columns, point has %d components"
            % (n_cols, len(point))
        )
    return Vector([
        sum(rows[i][j] * point.data[j] for j in range(n_cols))
        for i in range(n_rows)
    ])


def transform_points(matrix, points):
    return [transform_point(matrix, p) for p in points]


# ---------------------------------------------------------------------------
# Composition (apply first-to-last, so compose(A,B,C) = C @ B @ A)
# ---------------------------------------------------------------------------
def compose(*transforms):
    if not transforms:
        raise ValueError("compose() requires at least one transform")
    result = transforms[0]
    for t in transforms[1:]:
        result = t @ result
    return result


# ---------------------------------------------------------------------------
# 2x2 determinant
# ---------------------------------------------------------------------------
def det_2x2(matrix):
    if matrix.shape != (2, 2):
        raise ValueError("det_2x2 requires a 2x2 matrix")
    r = matrix.rows
    return r[0][0] * r[1][1] - r[0][1] * r[1][0]


# ---------------------------------------------------------------------------
# Eigenvalues / eigenvectors / eigendecomposition for 2x2
# ---------------------------------------------------------------------------
def eigenvalues_2x2(matrix):
    if matrix.shape != (2, 2):
        raise ValueError("eigenvalues_2x2 requires a 2x2 matrix")
    r = matrix.rows
    a, b = r[0]
    c, d = r[1]
    tr = a + d
    det = a * d - b * c
    disc = tr * tr - 4.0 * det
    if disc < -1e-12:
        re = tr / 2.0
        im = math.sqrt(-disc) / 2.0
        return (complex(re, im), complex(re, -im))
    if disc < 1e-12:
        return (tr / 2.0, tr / 2.0)
    sq = math.sqrt(disc)
    return ((tr + sq) / 2.0, (tr - sq) / 2.0)


def eigenvector_2x2(matrix, eigenvalue):
    if isinstance(eigenvalue, complex):
        raise ValueError("EIGENVECTOR_REQUIRES_REAL_EIGENVALUE")
    if matrix.shape != (2, 2):
        raise ValueError("eigenvector_2x2 requires a 2x2 matrix")
    r = matrix.rows
    a, b = r[0]
    c, d = r[1]
    m11 = a - eigenvalue
    m12 = b
    m21 = c
    m22 = d - eigenvalue
    if abs(m11) > 1e-12 or abs(m12) > 1e-12:
        vx, vy = -m12, m11
    elif abs(m21) > 1e-12 or abs(m22) > 1e-12:
        vx, vy = -m22, m21
    else:
        vx, vy = 1.0, 0.0
    n = math.hypot(vx, vy)
    if n < 1e-12:
        raise ValueError("ZERO_EIGENVECTOR")
    return Vector([vx / n, vy / n])


def eigenpairs_2x2(matrix):
    vals = eigenvalues_2x2(matrix)
    pairs = []
    for v in vals:
        try:
            vec = eigenvector_2x2(matrix, v)
            pairs.append((v, vec))
        except ValueError:
            pairs.append((v, None))
    return pairs


def eigendecomposition_2x2(matrix):
    if matrix.shape != (2, 2):
        raise ValueError("eigendecomposition_2x2 requires a 2x2 matrix")
    r = matrix.rows
    a, b = r[0]
    c, d = r[1]
    # Scalar matrix special case
    if abs(b) < 1e-12 and abs(c) < 1e-12 and abs(a - d) < 1e-12:
        V = Matrix.identity(2)
        D = Matrix([[a, 0.0], [0.0, a]])
        return (V, D, V)

    vals = eigenvalues_2x2(matrix)
    if any(isinstance(v, complex) for v in vals):
        raise ValueError("EIGENDECOMPOSITION_REQUIRES_REAL_EIGENVALUES")

    v1 = eigenvector_2x2(matrix, vals[0])
    v2 = eigenvector_2x2(matrix, vals[1])
    det_v = v1.data[0] * v2.data[1] - v1.data[1] * v2.data[0]
    if abs(det_v) < 1e-12:
        raise ValueError("EIGENDECOMPOSITION_NOT_DIAGONALIZABLE")

    V = Matrix([
        [v1.data[0], v2.data[0]],
        [v1.data[1], v2.data[1]],
    ])
    D = Matrix([[vals[0], 0.0], [0.0, vals[1]]])
    V_inv = V.inverse_2x2()

    reconstructed = (V @ D) @ V_inv
    rr = reconstructed.rows
    for i in range(2):
        for j in range(2):
            if abs(rr[i][j] - r[i][j]) > 1e-9:
                raise ValueError("EIGENDECOMPOSITION_VERIFICATION_FAILED")
    return (V, D, V_inv)


# ---------------------------------------------------------------------------
# AI / Civil helpers
# ---------------------------------------------------------------------------
def analyze_rnn_spectral_stability(matrix):
    vals = eigenvalues_2x2(matrix)
    mags = [abs(v) for v in vals]
    rho = max(mags)
    if rho < 1.0 - 1e-9:
        mode = "DECAY"
    elif rho > 1.0 + 1e-9:
        mode = "GROWTH"
    else:
        mode = "MARGINAL"
    return {
        "spectral_radius": rho,
        "eigenvalues": [complex(v) for v in vals],
        "mode": mode,
        "note": "Non-normal matrices may exhibit transient growth even if rho < 1",
    }


def mohr_principal_stresses_2d(sigma_x, sigma_y, tau_xy):
    tensor = Matrix([
        [sigma_x, tau_xy],
        [tau_xy, sigma_y],
    ])
    vals = eigenvalues_2x2(tensor)
    s1, s2 = sorted(vals, reverse=True)
    center = (sigma_x + sigma_y) / 2.0
    radius = math.sqrt(((sigma_x - sigma_y) / 2.0) ** 2 + tau_xy ** 2)
    return {
        "sigma_1": s1,
        "sigma_2": s2,
        "center": center,
        "radius": radius,
        "max_shear": radius,
        "tensor": tensor,
    }


# ---------------------------------------------------------------------------
# CLI: --self-test and --demo
# ---------------------------------------------------------------------------
def _close(a, b, tol=1e-9):
    return abs(float(a) - float(b)) < tol


def _vec_close(v, expected, tol=1e-9):
    if len(v) != len(expected):
        return False
    return all(abs(v.data[i] - expected[i]) < tol for i in range(len(expected)))


def _run_self_test():
    # 1. 2D rotation 90 degrees
    R = rotation_2d(math.pi / 2.0)
    r = transform_point(R, Vector([1.0, 0.0]))
    assert _vec_close(r, [0.0, 1.0]), "rotation_2d 90 failed"

    # 2. scaling
    S = scaling_2d(2.0, 3.0)
    r = transform_point(S, Vector([1.0, 1.0]))
    assert _vec_close(r, [2.0, 3.0]), "scaling_2d failed"

    # 3. shear_x determinant == 1
    assert _close(det_2x2(shear_x_2d(0.5)), 1.0), "shear_x det failed"

    # 4. shear_y determinant == 1
    assert _close(det_2x2(shear_y_2d(0.5)), 1.0), "shear_y det failed"

    # 5. reflection
    rf = reflection_x_2d()
    assert _close(det_2x2(rf), -1.0), "reflection det failed"
    r = transform_point(rf, Vector([2.0, 3.0]))
    assert _vec_close(r, [2.0, -3.0]), "reflection_x failed"

    # 6. 3D rotations: R^T R = I and det = 1
    for R3 in (rotation_3d_x(0.7), rotation_3d_y(0.7), rotation_3d_z(0.7)):
        prod = R3.transpose() @ R3
        pr = prod.rows
        for i in range(3):
            for j in range(3):
                expected = 1.0 if i == j else 0.0
                assert abs(pr[i][j] - expected) < 1e-9, "3D orthogonality failed"
        assert abs(R3.determinant() - 1.0) < 1e-9, "3D det failed"

    # 7. non-commutativity
    R45 = rotation_2d(math.pi / 4.0)
    Sx = scaling_2d(2.0, 1.0)
    SR = Sx @ R45
    RS = R45 @ Sx
    srr = SR.rows
    rsr = RS.rows
    diff = max(abs(srr[i][j] - rsr[i][j]) for i in range(2) for j in range(2))
    assert diff > 1e-6, "non-commutativity check failed"

    # 8. det(A @ B) == det(A) * det(B)
    A8 = rotation_2d(0.5)
    B8 = scaling_2d(2.0, 3.0)
    lhs = (A8 @ B8).determinant()
    rhs = A8.determinant() * B8.determinant()
    assert _close(lhs, rhs), "det multiplicativity failed"

    # 9. eigenvalues of [[2,1],[1,2]] -> {3,1}
    M9 = Matrix([[2.0, 1.0], [1.0, 2.0]])
    vals9 = sorted(eigenvalues_2x2(M9), reverse=True)
    assert _close(vals9[0], 3.0) and _close(vals9[1], 1.0), "eigenvalues [[2,1],[1,2]] failed"

    # 10. complex eigenvalues for 90-deg rotation
    R90 = rotation_2d(math.pi / 2.0)
    vals10 = eigenvalues_2x2(R90)
    assert all(isinstance(v, complex) for v in vals10), "complex eigen expected"
    assert _close(abs(vals10[0]), 1.0), "complex magnitude failed"
    assert _close(vals10[0].real, 0.0), "complex real part failed"

    # 11. defective matrix [[1,1],[0,1]] rejected
    Md = Matrix([[1.0, 1.0], [0.0, 1.0]])
    try:
        eigendecomposition_2x2(Md)
        raise AssertionError("defective matrix should not be diagonalizable")
    except ValueError as e:
        assert "NOT_DIAGONALIZABLE" in str(e), "defective rejection message wrong"

    # 12. transform unit square
    sq = [Vector([0.0, 0.0]), Vector([1.0, 0.0]),
          Vector([1.0, 1.0]), Vector([0.0, 1.0])]
    Rot = rotation_2d(math.pi / 4.0)
    transformed = transform_points(Rot, sq)
    assert len(transformed) == 4
    for t in transformed:
        assert len(t) == 2

    # 13. compose on 8 circle points: composition order
    points8 = [
        Vector([math.cos(2.0 * math.pi * i / 8.0),
                math.sin(2.0 * math.pi * i / 8.0)])
        for i in range(8)
    ]
    T1 = scaling_2d(2.0, 2.0)
    T2 = rotation_2d(math.pi / 6.0)
    T3 = shear_x_2d(0.1)
    combined = compose(T1, T2, T3)
    for p in points8:
        stepwise = transform_point(T3, transform_point(T2, transform_point(T1, p)))
        combined_r = transform_point(combined, p)
        assert _close(stepwise.data[0], combined_r.data[0]), "compose order failed (x)"
        assert _close(stepwise.data[1], combined_r.data[1]), "compose order failed (y)"

    # 14. Mohr principal stresses
    mohr = mohr_principal_stresses_2d(100.0, 50.0, 25.0)
    assert mohr["sigma_1"] >= mohr["sigma_2"], "Mohr ordering failed"
    assert _close(mohr["center"], 75.0), "Mohr center failed"
    assert _close(mohr["radius"], math.sqrt(1250.0)), "Mohr radius failed"

    # 15. optional numpy parity
    if importlib.util.find_spec("numpy") is not None:
        import numpy as np  # type: ignore
        npM = np.array(M9.rows)
        np_vals = sorted(np.linalg.eigvals(npM).real.tolist(), reverse=True)
        our_vals = sorted(eigenvalues_2x2(M9), reverse=True)
        for a, b in zip(np_vals, our_vals):
            assert abs(a - b) < 1e-9, "numpy parity failed"
    else:
        print("SKIPPED_OPTIONAL_LIB_NOT_INSTALLED: numpy")

    print("ALL 15 SELF-TESTS PASSED")
    sys.exit(0)


def _run_demo():
    print("=== 2D rotation 45 deg on unit square ===")
    R = rotation_2d(math.pi / 4.0)
    for p in (Vector([0, 0]), Vector([1, 0]), Vector([1, 1]), Vector([0, 1])):
        r = transform_point(R, p)
        print("  %s -> [%.4f, %.4f]" % (p.data, r.data[0], r.data[1]))

    print("=== Eigen of [[2,1],[1,2]] ===")
    M = Matrix([[2.0, 1.0], [1.0, 2.0]])
    vals = eigenvalues_2x2(M)
    print("  eigenvalues:", vals)
    V, D, Vinv = eigendecomposition_2x2(M)
    print("  V =", V.rows)
    print("  D =", D.rows)
    print("  V_inv =", Vinv.rows)

    print("=== RNN spectral stability of [[0.9, 0.1],[0, 0.8]] ===")
    A_rnn = Matrix([[0.9, 0.1], [0.0, 0.8]])
    info = analyze_rnn_spectral_stability(A_rnn)
    print("  spectral_radius=%.4f mode=%s" % (info["spectral_radius"], info["mode"]))

    print("=== Mohr circle for sigma_x=100, sigma_y=50, tau_xy=25 ===")
    mohr = mohr_principal_stresses_2d(100.0, 50.0, 25.0)
    print("  sigma_1=%.4f sigma_2=%.4f radius=%.4f"
          % (mohr["sigma_1"], mohr["sigma_2"], mohr["radius"]))
    sys.exit(0)


def _main():
    parser = argparse.ArgumentParser(description="Lesson 03 - Matrix Transformations")
    parser.add_argument("--self-test", action="store_true", help="run 15-point self test")
    parser.add_argument("--demo", action="store_true", help="run deterministic demo")
    args = parser.parse_args()
    if args.self_test:
        _run_self_test()
    elif args.demo:
        _run_demo()
    else:
        print("Usage: python transformations.py --self-test | --demo")


if __name__ == "__main__":
    _main()