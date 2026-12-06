import math
import random


def transpose(A):
    '''Return the transpose of matrix A.'''
    if not A:
        return []
    m, n = len(A), len(A[0])
    return [[A[i][j] for i in range(m)] for j in range(n)]


def matmul(A, B):
    '''Multiply matrices A (m x k) and B (k x n).'''
    if not A or not B:
        return []
    m, k = len(A), len(A[0])
    k2, n = len(B), len(B[0])
    if k != k2:
        raise ValueError("Cannot multiply {}x{} by {}x{}".format(m, k, k2, n))
    return [[sum(A[i][t] * B[t][j] for t in range(k)) for j in range(n)] for i in range(m)]


def matvec(A, v):
    '''Multiply matrix A by vector v.'''
    return [sum(A[i][j] * v[j] for j in range(len(v))) for i in range(len(A))]


def vec_norm(v):
    '''Euclidean norm of vector v.'''
    return math.sqrt(sum(x * x for x in v))


def normalize(v):
    '''Normalize vector v to unit length.'''
    n = vec_norm(v)
    if n < 1e-15:
        return v
    return [x / n for x in v]


def dot(a, b):
    '''Dot product of vectors a and b.'''
    return sum(x * y for x, y in zip(a, b))


def power_iteration(A, max_iter=1000, tol=1e-10, seed=42):
    '''Compute the dominant singular triplet of A via power iteration.'''
    m = len(A)
    n = len(A[0]) if A and A[0] else 0
    if m == 0 or n == 0:
        raise ValueError("Matrix must be non-empty")
    rng = random.Random(seed)
    v = normalize([rng.gauss(0, 1) for _ in range(n)])
    for _ in range(max_iter):
        u = matvec(A, v)
        u_norm = vec_norm(u)
        if u_norm < tol:
            break
        u = [x / u_norm for x in u]
        v_new = [sum(A[i][j] * u[i] for i in range(m)) for j in range(n)]
        v_new = normalize(v_new)
        change = vec_norm([v[j] - v_new[j] for j in range(n)])
        v = v_new
        if change < tol:
            break
    u = matvec(A, v)
    sigma = vec_norm(u)
    if sigma < tol:
        return [0.0] * m, 0.0, [0.0] * n
    u = [x / sigma for x in u]
    return u, sigma, v


def svd_from_scratch(A, max_iter=1000, tol=1e-10):
    '''Full SVD via deflation: A = U * diag(S) * V^T.'''
    if not A or not A[0]:
        return [], [], []
    m, n = len(A), len(A[0])
    k = min(m, n)
    U = [[0.0] * k for _ in range(m)]
    S = [0.0] * k
    V = [[0.0] * k for _ in range(n)]
    A_work = [row[:] for row in A]
    for i in range(k):
        u, sigma, v = power_iteration(A_work, max_iter, tol, seed=i + 42)
        S[i] = sigma
        for r in range(m): U[r][i] = u[r]
        for c in range(n): V[c][i] = v[c]
        for r in range(m):
            for c in range(n):
                A_work[r][c] -= sigma * u[r] * v[c]
    return U, S, V


def truncated_low_rank(U, S, V, k):
    '''Rank-k reconstruction U[:, :k] @ diag(S[:k]) @ V[:, :k]^T.'''
    if not U or not S or not V:
        return []
    m, n = len(U), len(V)
    result = [[0.0] * n for _ in range(m)]
    for i in range(min(k, len(S))):
        for r in range(m):
            for c in range(n):
                result[r][c] += U[r][i] * S[i] * V[c][i]
    return result


def image_compression_metrics(A, k):
    '''Return compression ratio and relative Frobenius error for rank-k truncation.'''
    if not A or not A[0]:
        return 0.0, 0.0
    m, n = len(A), len(A[0])
    U, S, V = svd_from_scratch(A)
    A_k = truncated_low_rank(U, S, V, k)
    err = 0.0
    norm = 0.0
    for i in range(m):
        for j in range(n):
            err += (A[i][j] - A_k[i][j]) ** 2
            norm += A[i][j] ** 2
    rel_err = 0.0 if norm < 1e-15 else math.sqrt(err / norm)
    storage_ratio = (k * (m + n + 1)) / (m * n) if m * n > 0 else 0.0
    return storage_ratio, rel_err


def denoise_signal(signal, k=1):
    '''Denoise a 1D signal by treating it as a Hankel matrix and truncating to rank k.'''
    n = len(signal)
    if n < 3:
        return list(signal)
    w = min(n // 2, 8)
    H = [[signal[i + j] for j in range(w)] for i in range(n - w + 1)]
    U, S, V = svd_from_scratch(H)
    H_k = truncated_low_rank(U, S, V, k)
    out = [0.0] * n
    for i in range(n - w + 1):
        out[i] = H_k[i][0]
    for j in range(1, w):
        out[n - w + j] = H_k[-1][j]
    return out


def pseudoinverse(U, S, V, tol=1e-10):
    '''Moore-Penrose pseudoinverse A+ = V @ diag(1/sigma) @ U^T.'''
    if not U or not S or not V:
        return []
    m, n = len(U), len(V)
    A_plus = [[0.0] * m for _ in range(n)]
    for i in range(len(S)):
        if S[i] < tol:
            continue
        inv = 1.0 / S[i]
        for r in range(n):
            for c in range(m):
                A_plus[r][c] += V[r][i] * inv * U[c][i]
    return A_plus


def pca_link(X, k):
    '''Return (components d x k, explained_variance ratio) via SVD on centered X.'''
    n = len(X)
    if n == 0:
        return [], []
    d = len(X[0])
    means = [sum(X[i][j] for i in range(n)) / n for j in range(d)]
    X_c = [[X[i][j] - means[j] for j in range(d)] for i in range(n)]
    U, S, V = svd_from_scratch(X_c)
    comps = [[V[d_i][i] for i in range(min(k, len(S)))] for d_i in range(d)]
    total_var = sum(s * s for s in S)
    explained = [s * s / total_var if total_var > 0 else 0.0 for s in S[:k]]
    return comps, explained
