def linear_predict(weights: list[float], bias: float, inputs: list[float]) -> float:
    if len(weights) != len(inputs):
        raise ValueError("Dimensi weights dan inputs tidak cocok")
    return sum(w * x for w, x in zip(weights, inputs)) + bias
