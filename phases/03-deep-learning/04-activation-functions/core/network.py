import random
from core.activations import gelu_exact

class Layer:
    def __init__(self, nin, nout, act_fn=gelu_exact, seed=42):
        rng = random.Random(seed)
        self.nin = nin
        self.nout = nout
        self.act_fn = act_fn
        self.w = [[rng.uniform(-1, 1) for _ in range(nin)] for _ in range(nout)]
        self.b = [rng.uniform(-1, 1) for _ in range(nout)]
        
    def forward(self, x):
        self.last_input = x
        self.last_out = []
        for j in range(self.nout):
            z = sum(self.w[j][i] * x[i] for i in range(self.nin)) + self.b[j]
            self.last_out.append(self.act_fn(z))
        return self.last_out

class Network:
    def __init__(self, sizes, act_fn=gelu_exact, seed=42):
        self.layers = []
        for i in range(len(sizes)-1):
            self.layers.append(Layer(sizes[i], sizes[i+1], act_fn, seed+i))
            
    def forward(self, x):
        for layer in self.layers:
            x = layer.forward(x)
        return x