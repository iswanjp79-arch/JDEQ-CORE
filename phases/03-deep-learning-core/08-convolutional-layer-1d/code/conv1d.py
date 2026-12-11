def conv1d(signal: list[float], kernel: list[float], stride: int = 1) -> list[float]:
    if len(kernel) > len(signal):
        return []
    out_len = (len(signal) - len(kernel)) // stride + 1
    out = []
    for i in range(out_len):
        start = i * stride
        window = signal[start:start + len(kernel)]
        val = sum(w * k for w, k in zip(window, kernel))
        out.append(val)
    return out
