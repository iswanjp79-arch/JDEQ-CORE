def max_pool1d(signal: list[float], pool_size: int, stride: int = None) -> list[float]:
    if stride is None:
        stride = pool_size
    out = []
    for i in range(0, len(signal) - pool_size + 1, stride):
        out.append(max(signal[i:i+pool_size]))
    return out
