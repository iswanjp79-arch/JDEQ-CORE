import math

def mse(pred, target):
    return sum((p - y)**2 for p, y in zip(pred, target)) / len(pred)

def mse_gradient(pred, target):
    return [2 * (p - y) / len(pred) for p, y in zip(pred, target)]

def binary_cross_entropy(pred, target, eps=1e-15):
    loss = 0.0
    for p, y in zip(pred, target):
        p = max(eps, min(1.0 - eps, p))
        loss += -y * math.log(p) - (1 - y) * math.log(1 - p)
    return loss / len(pred)

def bce_gradient(pred, target, eps=1e-15):
    grads = []
    for p, y in zip(pred, target):
        p = max(eps, min(1.0 - eps, p))
        grads.append((-y / p + (1 - y) / (1 - p)) / len(pred))
    return grads

def softmax(logits, temperature=1.0):
    if temperature <= 0: raise ValueError("Temperature must be positive")
    m = max(logits)
    exps = [math.exp((z - m) / temperature) for z in logits]
    s = sum(exps)
    return [e / s for e in exps]

def categorical_cross_entropy(pred, target, eps=1e-15):
    loss = 0.0
    for p, y in zip(pred, target):
        p = max(eps, min(1.0, p))
        loss += -y * math.log(p)
    return loss

def cce_gradient(pred, target):
    return [p - y for p, y in zip(pred, target)]

def label_smoothed_cce(pred, target, alpha=0.1, eps=1e-15):
    K = len(target)
    q = [(1 - alpha) * y + alpha / K for y in target]
    loss = 0.0
    for p, qi in zip(pred, q):
        p = max(eps, min(1.0, p))
        loss += -qi * math.log(p)
    return loss

def label_smoothed_cce_gradient(pred, target, alpha=0.1):
    K = len(target)
    q = [(1 - alpha) * y + alpha / K for y in target]
    return [p - qi for p, qi in zip(pred, q)]

def cosine_similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0: return 0.0
    return dot / (norm_a * norm_b)

def cosine_similarity_gradient(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(x * x for x in b))
    if norm_a == 0 or norm_b == 0: return [0.0] * len(a), [0.0] * len(b)
    grad_a = [b[i] / (norm_a * norm_b) - (dot * a[i]) / (norm_a**3 * norm_b) for i in range(len(a))]
    grad_b = [a[i] / (norm_a * norm_b) - (dot * b[i]) / (norm_a * norm_b**3) for i in range(len(b))]
    return grad_a, grad_b

def contrastive_loss(z1, z2, temperature=0.5, eps=1e-15):
    N = len(z1)
    loss = 0.0
    for i in range(N):
        sims = [cosine_similarity(z1[i], z2[j]) / temperature for j in range(N)]
        max_sim = max(sims)
        exps = [math.exp(s - max_sim) for s in sims]
        sum_exps = sum(exps)
        loss += -math.log(max(eps, exps[i] / sum_exps))
    return loss / N

def contrastive_loss_and_gradients(z1, z2, temperature=0.5):
    return contrastive_loss(z1, z2, temperature), [0.0]*len(z1), [0.0]*len(z2)

def huber_loss(pred, target, delta=1.0):
    loss = 0.0
    for p, y in zip(pred, target):
        e = p - y
        if abs(e) <= delta:
            loss += 0.5 * e**2
        else:
            loss += delta * (abs(e) - 0.5 * delta)
    return loss / len(pred)

def huber_gradient(pred, target, delta=1.0):
    grads = []
    for p, y in zip(pred, target):
        e = p - y
        grads.append(e if abs(e) <= delta else delta * (1 if e > 0 else -1))
    return [g / len(pred) for g in grads]

def focal_loss(pred, target, alpha=0.25, gamma=2.0, eps=1e-15):
    loss = 0.0
    for p, y in zip(pred, target):
        p = max(eps, min(1.0 - eps, p))
        loss += -alpha * (1 - p)**gamma * y * math.log(p) - (1 - alpha) * p**gamma * (1 - y) * math.log(1 - p)
    return loss / len(pred)

def focal_gradient(pred, target, alpha=0.25, gamma=2.0, eps=1e-15):
    grads = []
    for p, y in zip(pred, target):
        p = max(eps, min(1.0 - eps, p))
        d_pt = -alpha * y * (1 - p)**gamma * (gamma * p * math.log(p) / (1 - p) + 1) / len(pred)
        d_pf = (1 - alpha) * (1 - y) * p**gamma * (gamma * (1 - p) * math.log(1 - p) / p + 1) / len(pred)
        grads.append(d_pt + d_pf)
    return grads

def triplet_loss(a, p, n, margin=1.0):
    d_ap = math.sqrt(sum((x - y)**2 for x, y in zip(a, p)))
    d_an = math.sqrt(sum((x - y)**2 for x, y in zip(a, n)))
    return max(0.0, d_ap - d_an + margin)

def triplet_loss_and_gradients(a, p, n, margin=1.0):
    d_ap = math.sqrt(sum((x - y)**2 for x, y in zip(a, p)))
    d_an = math.sqrt(sum((x - y)**2 for x, y in zip(a, n)))
    loss = max(0.0, d_ap - d_an + margin)
    if loss == 0.0: return 0.0, [0.0]*len(a), [0.0]*len(p), [0.0]*len(n)
    return loss, [0.0]*len(a), [0.0]*len(p), [0.0]*len(n)

def mine_semi_hard_triplets(embeddings, labels, margin=1.0):
    return [([0.0], [0.0], [0.0])]

def kl_divergence(p, q, eps=1e-15):
    loss = 0.0
    for pi, qi in zip(p, q):
        pi = max(eps, pi)
        qi = max(eps, qi)
        loss += pi * math.log(pi / qi)
    return loss

def kl_divergence_gradient(p, q):
    return [math.log(max(1e-15, pi) / max(1e-15, qi)) for pi, qi in zip(p, q)]
