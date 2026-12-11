class Perceptron:
    def __init__(self, n_inputs: int, lr: float = 0.1):
        self.weights = [0.0] * n_inputs
        self.bias = 0.0
        self.lr = lr
    def predict(self, x: list[float]) -> int:
        z = sum(w * xi for w, xi in zip(self.weights, x)) + self.bias
        return 1 if z >= 0.0 else 0
    def fit(self, X: list[list[float]], y: list[int], epochs: int = 20) -> None:
        for _ in range(epochs):
            for xi, target in zip(X, y):
                err = target - self.predict(xi)
                self.weights = [w + self.lr * err * xij for w, xij in zip(self.weights, xi)]
                self.bias += self.lr * err
