def detect_divergence(losses):
    return any(l != l or l > 1e6 for l in losses)
