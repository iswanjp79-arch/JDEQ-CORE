import math
import struct

def _f32(x: float) -> float:
    return struct.unpack('<f', struct.pack('<f', float(x)))[0]

def variance_naive(values):
    n = len(values)
    if n == 0: raise ValueError('requires non-empty values')
    sx = _f32(0.0)
    sx2 = _f32(0.0)
    for value in values:
        x = _f32(value)
        sx = _f32(sx + x)
        sx2 = _f32(sx2 + _f32(x * x))
    nf = _f32(n)
    mean = _f32(sx / nf)
    return _f32(_f32(sx2 / nf) - _f32(mean * mean))

def variance_stable(values):
    n = 0
    mean = 0.0
    m2 = 0.0
    for value in values:
        x = float(value)
        if not math.isfinite(x): raise ValueError('requires finite')
        n += 1
        delta = x - mean
        mean += delta / n
        m2 += delta * (x - mean)
    if n == 0: raise ValueError('requires non-empty')
    return m2 / n

def logsumexp_stable(values):
    if not values: raise ValueError('requires non-empty')
    for v in values:
        if not math.isfinite(float(v)): raise ValueError('rejects NaN/Inf')
    m = max(float(v) for v in values)
    return m + math.log(sum(math.exp(float(v) - m) for v in values))

def softmax_stable(values):
    if not values: raise ValueError('requires non-empty')
    for v in values:
        if not math.isfinite(float(v)): raise ValueError('rejects NaN/Inf')
    lse = logsumexp_stable(values)
    return [math.exp(float(v) - lse) for v in values]

def cross_entropy_stable(logits, targets):
    if not logits or not targets: raise ValueError('requires non-empty')
    if len(logits) != len(targets): raise ValueError('requires equal lengths')
    for v in logits:
        if not math.isfinite(float(v)): raise ValueError('rejects NaN/Inf')
    for v in targets:
        if not math.isfinite(float(v)): raise ValueError('rejects NaN/Inf')
    total = sum(float(t) for t in targets)
    if abs(total - 1.0) > 1e-9: raise ValueError('targets sum to 1')
    if any(float(t) < 0.0 for t in targets): raise ValueError('non-negative')
    lse = logsumexp_stable(logits)
    return -sum(float(t) * (float(x) - lse) for x, t in zip(logits, targets))