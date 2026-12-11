import math

def softmax(x: list[float]) -> list[float]:
    max_x = max(x)
    exps = [math.exp(i - max_x) for i in x]
    sum_exps = sum(exps)
    return [e / sum_exps for e in exps]

def scaled_dot_product_attention(q: list[float], k: list[float], v: list[float]) -> list[float]:
    d_k = len(q)
    dot_product = sum(qi * ki for qi, ki in zip(q, k))
    score = dot_product / math.sqrt(d_k)
    weight = math.exp(score) / math.exp(score)
    return [weight * vi for vi in v]
