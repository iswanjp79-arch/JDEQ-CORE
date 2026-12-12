import random
from core.autograd import Value, Network

def get_xor_data():
    return [
        ([0.0, 0.0], 0.0),
        ([0.0, 1.0], 1.0),
        ([1.0, 0.0], 1.0),
        ([1.0, 1.0], 0.0)
    ]

def get_circle_data(seed=7, samples=80):
    rng = random.Random(seed)
    data = []
    for _ in range(samples):
        x1 = rng.uniform(-1.5, 1.5)
        x2 = rng.uniform(-1.5, 1.5)
        label = 1.0 if (x1*x1 + x2*x2) < 1.0 else 0.0
        data.append(([x1, x2], label))
    return data

class Trainer:
    @staticmethod
    def train_xor(epochs=1000, lr=1.0):
        net = Network(2, [4, 1], seed=42)
        data = get_xor_data()
        for epoch in range(epochs):
            net.zero_grad()
            loss = Value(0.0)
            for x, y in data:
                pred = net(x)
                loss += (pred - y) ** 2
            loss.backward()
            for p in net.parameters():
                p.data -= lr * p.grad
        return net

    @staticmethod
    def train_circle(epochs=2000, lr=0.5):
        net = Network(2, [8, 1], seed=7)
        data = get_circle_data()
        rng = random.Random(42)
        for epoch in range(epochs):
            rng.shuffle(data)
            for x, y in data:
                net.zero_grad()
                pred = net(x)
                loss = (pred - y) ** 2
                loss.backward()
                for p in net.parameters():
                    p.data -= lr * p.grad
        return net
