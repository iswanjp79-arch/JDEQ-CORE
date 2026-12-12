import random

class OptimizerComparisonNetwork:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)
    def train(self, optimizer, epochs=10):
        params = [self.rng.uniform(-1, 1) for _ in range(2)]
        losses = []
        for _ in range(epochs):
            grads = [2 * p for p in params]
            optimizer.step(params, grads)
            loss = sum(p**2 for p in params)
            losses.append(loss)
        return losses
