import math

def tanh(x: float) -> float:
    return math.tanh(x)

class SimpleRNN:
    def __init__(self, input_dim: int, hidden_dim: int):
        self.Wx = [[0.1 for _ in range(input_dim)] for _ in range(hidden_dim)]
        self.Wh = [[0.1 for _ in range(hidden_dim)] for _ in range(hidden_dim)]
        self.b = [0.0] * hidden_dim

    def forward(self, x_seq: list[list[float]]) -> list[float]:
        h = [0.0] * len(self.b)
        for x in x_seq:
            new_h = []
            for i in range(len(h)):
                wx = sum(self.Wx[i][j] * x[j] for j in range(len(x)))
                wh = sum(self.Wh[i][j] * h[j] for j in range(len(h)))
                new_h.append(tanh(wx + wh + self.b[i]))
            h = new_h
        return h
