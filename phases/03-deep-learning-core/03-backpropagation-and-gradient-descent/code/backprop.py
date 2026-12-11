class GradientDescent:
    def __init__(self, lr: float = 0.01):
        self.lr = lr
    def step(self, weights: list[float], gradients: list[float]) -> list[float]:
        return [w - self.lr * g for w, g in zip(weights, gradients)]

def mse_grad(y_true: float, y_pred: float) -> float:
    return 2 * (y_pred - y_true)
