import math

def softmax(logits: list[float]) -> list[float]:
    max_logit = max(logits)
    exps = [math.exp(x - max_logit) for x in logits]
    sum_exps = sum(exps)
    return [e / sum_exps for e in exps]

def cross_entropy(probs: list[float], target_idx: int) -> float:
    return -math.log(probs[target_idx] + 1e-9)
