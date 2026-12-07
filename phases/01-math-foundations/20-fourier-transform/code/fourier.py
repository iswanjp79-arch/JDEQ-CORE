import numpy as np
def dft(x):
    x = np.asarray(x, dtype=complex)
    N = len(x)
    if N == 0: raise ValueError("Empty array")
    return np.array([np.sum(x * np.exp(-2j * np.pi * k * np.arange(N) / N)) for k in range(N)])

def fft(x):
    x = np.asarray(x, dtype=complex)
    N = len(x)
    if N <= 1: return x
    if N % 2 != 0: raise ValueError("Length must be power of 2")
    even = fft(x[0::2])
    odd = fft(x[1::2])
    # PERBAIKAN: Gunakan pembagian / bukan floor division //
    T = np.exp(-2j * np.pi * np.arange(N // 2) / N) * odd
    return np.concatenate([even + T, even - T])