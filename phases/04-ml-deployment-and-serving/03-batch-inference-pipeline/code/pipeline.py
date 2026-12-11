def batch_predict(model_weights: list[float], model_bias: float, dataset: list[list[float]]) -> list[float]:
    return [sum(w * x for w, x in zip(model_weights, row)) + model_bias for row in dataset]
