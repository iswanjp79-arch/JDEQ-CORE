import numpy as np
import math

def _val(x):
    x = np.asarray(x, dtype=float)
    if x.size == 0: raise ValueError("Empty array")
    if np.any(np.isnan(x)): raise ValueError("NaN found")
    if np.any(np.isinf(x)): raise ValueError("Inf found")
    return x

def softmax_naive(x):
    x = _val(x)
    e = np.exp(x)
    return e / np.sum(e)

def softmax_stable(x):
    x = _val(x)
    e = np.exp(x - np.max(x))
    return e / np.sum(e)

def logsumexp_naive(x):
    x = _val(x)
    return np.log(np.sum(np.exp(x)))

def logsumexp_stable(x):
    x = _val(x)
    m = np.max(x)
    return m + np.log(np.sum(np.exp(x - m)))

def cross_entropy_naive(logits, target):
    logits = _val(logits)
    return -np.log(softmax_naive(logits)[target])

def cross_entropy_stable(logits, target):
    logits = _val(logits)
    return -(logits[target] - logsumexp_stable(logits))

def numerical_gradient(f, x, h=1e-5):
    x = np.asarray(x, dtype=float)
    grad = np.zeros_like(x)
    it = np.nditer(x, flags=['multi_index'], op_flags=['readwrite'])
    while not it.finished:
        idx = it.multi_index
        old = x[idx]
        x[idx] = old + h
        fp = f(x)
        x[idx] = old - h
        fm = f(x)
        grad[idx] = (fp - fm) / (2 * h)
        x[idx] = old
        it.iternext()
    return grad

def check_gradient(f, x, analytic_grad, h=1e-5):
    num_grad = numerical_gradient(f, x, h)
    diff = np.abs(num_grad - analytic_grad)
    denom = np.maximum(1e-8, np.abs(num_grad) + np.abs(analytic_grad))
    return np.max(diff / denom)

def float32_to_float16_round(x):
    return np.asarray(x, dtype=np.float32).astype(np.float16).astype(np.float32)

def simulate_bfloat16(x):
    '''
    Simulate bfloat16 by truncating the lower 16 bits of the float32 mantissa.
    This is a simulation, not a full hardware emulator.
    '''
    x = np.asarray(x, dtype=np.float32)
    bits = x.view(np.uint32)
    bits &= 0xFFFF0000
    return bits.view(np.float32)

def clip_by_norm(grad, max_norm):
    grad = np.asarray(grad, dtype=float)
    norm = np.linalg.norm(grad)
    if norm > max_norm: return grad * (max_norm / norm)
    return grad

def check_tensor(tensor):
    tensor = np.asarray(tensor)
    if np.any(np.isnan(tensor)): raise ValueError("NaN found")
    if np.any(np.isinf(tensor)): raise ValueError("Inf found")
    return {"min": float(np.min(tensor)), "max": float(np.max(tensor)), "mean": float(np.mean(tensor)), "std": float(np.std(tensor))}

def variance_naive(x):
    x = np.asarray(x, dtype=np.float32)
    mean = np.float32(np.mean(x))
    return float(np.mean((x - mean) ** 2))

def welford_variance(x, ddof=0):
    x = np.asarray(x, dtype=float)
    n = len(x)
    mean, M2 = 0.0, 0.0
    for i, xi in enumerate(x):
        delta = xi - mean
        mean += delta / (i + 1)
        M2 += delta * (xi - mean)
    if n <= ddof: raise ValueError("ddof too large")
    return M2 / (n - ddof)
