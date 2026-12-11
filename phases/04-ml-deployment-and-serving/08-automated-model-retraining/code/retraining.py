def should_retrain(drift_score: float, threshold: float = 0.2, performance_drop: float = 0.0) -> bool:
    if drift_score > threshold or performance_drop > 0.05:
        return True
    return False
