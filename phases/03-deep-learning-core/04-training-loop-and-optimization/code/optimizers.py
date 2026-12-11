class SGD:
    def __init__(self, lr: float = 0.01):
        self.lr = lr

    def step(self, weights: list[float], gradients: list[float]) -> list[float]:
        return [w - self.lr * g for w, g in zip(weights, gradients)]

class Momentum:
    def __init__(self, lr: float = 0.01, momentum: float = 0.9):
        self.lr = lr
        self.momentum = momentum
        self.v = None

    def step(self, weights: list[float], gradients: list[float]) -> list[float]:
        if self.v is None:
            self.v = [0.0] * len(weights)
        self.v = [self.momentum * v - self.lr * g for v, g in zip(self.v, gradients)]
        return [w + v for w, v in zip(weights, self.v)]
