def detect_mean_shift(baseline_mean: float, production_mean: float, threshold: float = 0.1) -> bool:
    diff = abs(baseline_mean - production_mean)
    return diff > threshold
