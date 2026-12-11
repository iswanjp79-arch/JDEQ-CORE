class ABTestRouter:
    def __init__(self, split_ratio: float = 0.5):
        self.split_ratio = split_ratio

    def route(self, user_id: int) -> str:
        if (user_id % 100) / 100.0 < self.split_ratio:
            return "model_A"
        return "model_B"
