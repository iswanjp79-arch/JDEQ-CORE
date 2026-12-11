import math

def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-z))

def relu(z: float) -> float:
    return max(0.0, z)

def tanh(z: float) -> float:
    return math.tanh(z)

class DenseLayer:
    def __init__(self, w: list[list[float]], b: list[float], act):
        self.w = w; self.b = b; self.act = act
    def forward(self, x: list[float]) -> list[float]:
        out = []
        for i in range(len(self.w)):
            z = sum(self.w[i][j] * x[j] for j in range(len(x))) + self.b[i]
            out.append(self.act(z))
        return out

class MLPForward:
    def __init__(self, layers: list[DenseLayer]):
        self.layers = layers
    def forward(self, x: list[float]) -> list[float]:
        for layer in self.layers:
            x = layer.forward(x)
        return x
