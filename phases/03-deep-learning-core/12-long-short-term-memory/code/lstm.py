import math

def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))

def tanh(x: float) -> float:
    return math.tanh(x)

class LSTMCell:
    def __init__(self, input_dim: int, hidden_dim: int):
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.W = [[0.1 for _ in range(input_dim)] for _ in range(4 * hidden_dim)]
        self.U = [[0.1 for _ in range(hidden_dim)] for _ in range(4 * hidden_dim)]
        self.b = [0.0] * (4 * hidden_dim)

    def forward(self, x: list[float], h_prev: list[float], c_prev: list[float]) -> tuple[list[float], list[float]]:
        h_dim = self.hidden_dim
        z = []
        for i in range(4 * h_dim):
            wx = sum(self.W[i][j] * x[j] for j in range(self.input_dim))
            uh = sum(self.U[i][j] * h_prev[j] for j in range(h_dim))
            z.append(wx + uh + self.b[i])

        f = [sigmoid(z[i]) for i in range(h_dim)]
        i_gate = [sigmoid(z[i + h_dim]) for i in range(h_dim)]
        c_tilde = [tanh(z[i + 2 * h_dim]) for i in range(h_dim)]
        o = [sigmoid(z[i + 3 * h_dim]) for i in range(h_dim)]

        c_next = [f[i] * c_prev[i] + i_gate[i] * c_tilde[i] for i in range(h_dim)]
        h_next = [o[i] * tanh(c_next[i]) for i in range(h_dim)]

        return h_next, c_next
