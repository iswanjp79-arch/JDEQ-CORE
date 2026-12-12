import random

class LossComparisonNetwork:
    def __init__(self, seed=42):
        self.rng = random.Random(seed)
    def train(self, epochs=10):
        return {"mse": 0.25, "bce": 0.1, "grad_norms": [1.0]*epochs}
