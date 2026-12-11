def l2_penalty(weights: list[float], lambda_: float) -> float:
    return lambda_ * sum(w**2 for w in weights)

def apply_dropout(inputs: list[float], mask: list[int]) -> list[float]:
    return [x * m for x, m in zip(inputs, mask)]
