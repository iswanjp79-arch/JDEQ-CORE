import math
import random


def transpose(A):
    '''Return transpose of A.'''
    if not A: return []
    m, n = len(A), len(A[0])
    return [[A[i][j] for i in range(m)] for j in range(n)]


def matmul(A, B):
    '''Multiply A (m x k) and B (k x n).'''
    if not A or not B: return []
    m, k = len(A), len(A[0])
    if k != len(B): raise ValueError("dim mismatch")
    n = len(B[0])
    return [[sum(A[i][t]*B[t][j] for t in range(k)) for j in range(n)] for i in range(m)]


def matvec(A, v):
    return [sum(A[i][j]*v[j] for j in range(len(v))) for i in range(len(A))]


def vec_norm(v):
    return math.sqrt(sum(x*x for x in v))


def normalize(v):
    n = vec_norm(v)
    if n < 1e-15: return v
    return [x/n for x in v]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def svd(A, max_iter=1000, tol=1e-10):
    '''SVD via power iteration with deflation.'''
    if not A: return [], [], []
    m = len(A); n = len(A[0]) if A[0] else 0
    if m == 0 or n == 0: return [], [], []
    k = min(m, n)
    U = [[0.0]*k for _ in range(m)]
    S = [0.0]*k
    V = [[0.0]*k for _ in range(n)]
    A_work = [row[:] for row in A]
    AT_work = transpose(A_work)
    for i in range(k):
        rng = random.Random(i + 42)
        v = normalize([rng.gauss(0, 1) for _ in range(n)])
        for _ in range(max_iter):
            for j in range(i):
                proj = sum(v[t]*V[t][j] for t in range(n))
                v = [v[t] - proj*V[t][j] for t in range(n)]
            v = normalize(v)
            u = matvec(A_work, v)
            un = vec_norm(u)
            if un < tol: break
            u = [x/un for x in u]
            v_new = [sum(AT_work[j][t]*u[t] for t in range(m)) for j in range(n)]
            v_new = normalize(v_new)
            change = vec_norm([v[t] - v_new[t] for t in range(n)])
            v = v_new
            if change < tol: break
        u = matvec(A_work, v)
        sigma = vec_norm(u)
        if sigma < tol:
            S[i] = 0.0
            continue
        u = [x/sigma for x in u]
        S[i] = sigma
        for r in range(m): U[r][i] = u[r]
        for t in range(n): V[t][i] = v[t]
        for r in range(m):
            for c in range(n):
                A_work[r][c] -= sigma * u[r] * v[c]
        AT_work = transpose(A_work)
    return U, S, V


def reconstruct(U, S, V, k):
    if not U or not S or not V: return []
    m = len(U); n = len(V)
    result = [[0.0]*n for _ in range(m)]
    for i in range(min(k, len(S))):
        for r in range(m):
            for c in range(n):
                result[r][c] += U[r][i] * S[i] * V[c][i]
    return result


def truncated_svd(A, k, max_iter=1000, tol=1e-10):
    U, S, V = svd(A, max_iter, tol)
    return reconstruct(U, S, V, k)


def relative_frobenius_error(A, B):
    if not A: return 0.0
    err = 0.0; norm = 0.0
    for i in range(len(A)):
        for j in range(len(A[0])):
            err += (A[i][j] - B[i][j])**2
            norm += A[i][j]**2
    if norm < 1e-15: return 0.0
    return math.sqrt(err/norm)


def pseudoinverse(U, S, V, tol=1e-10):
    if not U or not S or not V: return []
    m = len(U); n = len(V)
    A_plus = [[0.0]*m for _ in range(n)]
    for i in range(len(S)):
        if S[i] < tol: continue
        inv = 1.0 / S[i]
        for r in range(n):
            for c in range(m):
                A_plus[r][c] += V[r][i] * inv * U[c][i]
    return A_plus


def least_squares(A, b):
    U, S, V = svd(A)
    A_plus = pseudoinverse(U, S, V)
    return matvec(A_plus, b)


def pca(X, k):
    n = len(X)
    if n == 0: return [], []
    d = len(X[0])
    means = [sum(X[i][j] for i in range(n))/n for j in range(d)]
    X_c = [[X[i][j] - means[j] for j in range(d)] for i in range(n)]
    U, S, V = svd(X_c)
    comps = [[V[d_i][i] for i in range(min(k, len(S)))] for d_i in range(d)]
    exp_var = [s*s/(n-1) for s in S[:k]]
    return comps, exp_var


def noise_reduction_demo(signal, noise, noise_level, seed=42):
    n = len(signal)
    noisy = [signal[i] + noise_level * noise[i] for i in range(n)]
    w = min(n // 2, 8)
    if w < 2: return noisy
    Hankel = [[noisy[i+j] for j in range(w)] for i in range(n - w + 1)]
    approx = truncated_svd(Hankel, 1)
    denoised = [0.0]*n
    for i in range(n - w + 1):
        denoised[i] = approx[i][0]
    for j in range(1, w):
        denoised[n - w + j] = approx[-1][j]
    return denoised


def image_compression_demo(image, k):
    return truncated_svd(image, k)
