import math

class GradientHealthGovernor:
    def __init__(self, vanishing_thresh=0.001, exploding_thresh=100.0):
        self.vanishing_thresh = vanishing_thresh
        self.exploding_thresh = exploding_thresh
        self.action_taken = "NONE"

    def diagnose(self, grad_norm, dead_ratio):
        warnings = []
        if grad_norm < self.vanishing_thresh:
            warnings.append("VANISHING_GRADIENT")
        if grad_norm > self.exploding_thresh:
            warnings.append("EXPLODING_GRADIENT")
        if dead_ratio > 0.5:
            warnings.append("HIGH_DEAD_NEURON_RATE")
        return {
            "grad_norm": grad_norm,
            "dead_ratio": dead_ratio,
            "warnings": warnings,
            "action_taken": self.action_taken
        }