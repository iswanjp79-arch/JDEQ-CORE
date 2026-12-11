class ModelMonitor:
    def __init__(self):
        self.predictions = []
        self.actuals = []

    def log(self, prediction: float, actual: float):
        self.predictions.append(prediction)
        self.actuals.append(actual)

    def accuracy(self) -> float:
        if not self.predictions:
            return 0.0
        correct = sum(1 for p, a in zip(self.predictions, self.actuals) if round(p) == round(a))
        return correct / len(self.predictions)
