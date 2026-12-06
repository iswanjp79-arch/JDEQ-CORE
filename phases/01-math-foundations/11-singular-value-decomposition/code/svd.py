"""SVD implementation for Phase 01 Lesson 11."""
import numpy as np

def _validate_matrix(A):
    A = np.array(A, dtype=float)
    if A.size == 0 or A.ndim != 2:
        raise ValueError("Matrix must be non-empty and 2-dimensional")
    if np.isnan(A).any() or np.isinf(A).any():
        raise ValueError("Matrix must not contain NaN or Inf")
    return A

def power_iteration_svd(A, k=2, max_iter=1000, tol=1e-10, seed=42):
    A = _validate_matrix(A)
    m, n = A.shape
    U = np.zeros((m, k))
    S = np.zeros(k)
    Vt = np.zeros((k, n))
    
    rng = np.random.default_rng(seed)
    A_temp = A.copy()
    
    for i in range(k):
        v = rng.random(n)
        v = v / np.linalg.norm(v)
        
        for iteration in range(max_iter):
            u = A_temp @ v
            u_norm = np.linalg.norm(u)
            if u_norm < tol: break
            u = u / u_norm
            
            v_new = A_temp.T @ u
            v_norm = np.linalg.norm(v_new)
            if v_norm < tol: break
            v_new = v_new / v_norm
            
            for j in range(i):
                v_new = v_new - np.dot(v_new, Vt[j, :]) * Vt[j, :]
            v_norm = np.linalg.norm(v_new)
            if v_norm < tol: break
            v_new = v_new / v_norm
            
            if np.abs(np.dot(v, v_new) - 1.0) < tol:
                v = v_new
                break
            v = v_new
        else:
            raise RuntimeError(f"Power iteration did not converge in {max_iter} iterations.")
            
        u = A_temp @ v
        sigma = np.linalg.norm(u)
        if sigma > tol:
            u = u / sigma
            U[:, i] = u
            S[i] = sigma
            Vt[i, :] = v
            A_temp = A_temp - sigma * np.outer(u, v)
            
    return U, S, Vt

def truncated_svd(A, k, max_iter=1000, tol=1e-10, seed=42):
    return power_iteration_svd(A, k, max_iter, tol, seed)

def reconstruct_svd(U, S, Vt):
    return U @ np.diag(S) @ Vt

def compression_metrics(original, reconstructed, k):
    original = _validate_matrix(original)
    m, n = original.shape
    original_elements = m * n
    compressed_elements = k * (m + n + 1)
    compression_ratio = original_elements / compressed_elements
    frobenius_error = np.linalg.norm(original - reconstructed)
    relative_error = frobenius_error / np.linalg.norm(original)
    return {
        'frobenius_error': frobenius_error,
        'relative_error': relative_error,
        'original_elements': original_elements,
        'compressed_elements': compressed_elements,
        'compression_ratio': compression_ratio
    }

def pseudoinverse_svd(A, k=None, rcond=1e-10):
    A = _validate_matrix(A)
    U, S, Vt = np.linalg.svd(A) if k is None else power_iteration_svd(A, k)
    S_inv = np.zeros_like(S)
    for i in range(len(S)):
        if S[i] > rcond:
            S_inv[i] = 1.0 / S[i]
    return Vt.T @ np.diag(S_inv) @ U.T

def least_squares_svd(A, b, k=None):
    A_pinv = pseudoinverse_svd(A, k)
    return A_pinv @ b

def pca_from_svd(X, k):
    X = _validate_matrix(X)
    mean = np.mean(X, axis=0)
    X_centered = X - mean
    U, S, Vt = np.linalg.svd(X_centered, full_matrices=False)
    return U[:, :k], S[:k], Vt[:k, :], mean

def lsa_project(docs_matrix, k):
    docs_matrix = _validate_matrix(docs_matrix)
    U, S, Vt = np.linalg.svd(docs_matrix, full_matrices=False)
    return U[:, :k] @ np.diag(S[:k])