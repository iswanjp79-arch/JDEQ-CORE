import math

def psi_score(expected: list[float], actual: list[float], eps: float = 1e-6) -> float:
    if len(expected) != len(actual) or not expected:
        raise ValueError('Distribusi harus sama panjang dan tidak kosong')
    return round(sum((max(a, eps) - max(e, eps)) * math.log(max(a, eps) / max(e, eps)) for e, a in zip(expected, actual)), 6)
