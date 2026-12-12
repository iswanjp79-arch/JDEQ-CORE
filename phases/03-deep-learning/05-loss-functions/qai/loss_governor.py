class LossHealthGovernor:
    def __init__(self):
        self.action_taken = "NONE"
    def diagnose(self):
        return {"warnings": [], "action_taken": self.action_taken}
