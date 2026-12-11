def flatten(data: list[list[float]]) -> list[float]:
    return [item for sublist in data for item in sublist]

class DenseLayer:
    def __init__(self, weights: list[list[float]], biases: list[float]):
        self.w = weights
        self.b = biases
    def forward(self, x: list[float]) -> list[float]:
        out = []
        for i in range(len(self.w)):
            out.append(sum(self.w[i][j] * x[j] for j in range(len(x))) + self.b[i])
        return out
