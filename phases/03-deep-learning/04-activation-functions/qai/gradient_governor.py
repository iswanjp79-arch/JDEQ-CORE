from core.diagnostics import GradientHealthGovernor
from core.network import Network

def run_governor_test():
    gov = GradientHealthGovernor()
    net = Network([2, 50, 50, 50, 1], act_fn=lambda x: x * 0.1)
    out = net.forward([1.0, 1.0])
    grad_norm = 1e-5
    return gov.diagnose(grad_norm, 0.1)