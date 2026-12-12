class OptimizerHealthGovernor:
    def __init__(self):
        self.action_taken = "NONE"
    def diagnose(self, losses):
        warnings = []
        if any(l > 1e6 for l in losses):
            warnings.append("DIVERGENCE_DETECTED")
        if losses[-1] >= losses[0]:
            warnings.append("STAGNATION_OR_INCREASE")
        return {"warnings": warnings, "action_taken": self.action_taken}
