import math
import random

def factorial(n):
    if not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative integer")
    return math.factorial(n)

def combinations(n, k):
    if not isinstance(n, int) or not isinstance(k, int) or n < 0 or k < 0 or k > n:
        raise ValueError("n and k must be non-negative integers with k <= n")
    return math.comb(n, k)

def conditional_probability(p_a_and_b, p_b):
    if p_b <= 0 or p_a_and_b < 0 or p_a_and_b > p_b:
        raise ValueError("Invalid probabilities")
    return p_a_and_b / p_b

def bernoulli_pmf(k, p):
    if k not in (0, 1):
        raise ValueError("k must be 0 or 1")
    if p < 0.0 or p > 1.0:
        raise ValueError("p must be in [0, 1]")
    return (p ** k) * ((1.0 - p) ** (1 - k))

def categorical_pmf(k, probs):
    if not isinstance(probs, list) or len(probs) == 0:
        raise ValueError("probs must be a non-empty list")
    if any(p < 0.0 for p in probs):
        raise ValueError("probabilities must be non-negative")
    if abs(sum(probs) - 1.0) > 1e-9:
        raise ValueError("probabilities must sum to 1")
    if k < 0 or k >= len(probs):
        raise ValueError("k out of range")
    return probs[k]

def poisson_pmf(k, lam):
    if k < 0:
        raise ValueError("k must be non-negative")
    if lam < 0:
        raise ValueError("lambda must be non-negative")
    if lam == 0.0:
        return 1.0 if k == 0 else 0.0
    return (lam ** k) * math.exp(-lam) / math.factorial(k)

def uniform_pdf(x, a, b):
    if b <= a:
        raise ValueError("b must be greater than a")
    if x < a or x > b:
        return 0.0
    return 1.0 / (b - a)

def normal_pdf(x, mu, sigma):
    if sigma <= 0:
        raise ValueError("sigma must be > 0")
    z = (x - mu) / sigma
    return (1.0 / (sigma * math.sqrt(2.0 * math.pi))) * math.exp(-0.5 * z * z)

def exponential_pdf(x, lam):
    if lam <= 0:
        raise ValueError("lambda must be > 0")
    if x < 0:
        raise ValueError("x must be non-negative")
    return lam * math.exp(-lam * x)

def expected_value(values, probs):
    if len(values) != len(probs) or len(values) == 0:
        raise ValueError("values and probs must be non-empty and equal length")
    if abs(sum(probs) - 1.0) > 1e-9:
        raise ValueError("probabilities must sum to 1")
    return sum(v * p for v, p in zip(values, probs))

def variance(values, probs):
    mu = expected_value(values, probs)
    return sum(p * ((v - mu) ** 2) for v, p in zip(values, probs))

def joint_to_marginals(joint_probs):
    if not joint_probs or not joint_probs[0]:
        raise ValueError("joint matrix must be non-empty")
    rows = len(joint_probs)
    cols = len(joint_probs[0])
    if any(len(r) != cols for r in joint_probs):
        raise ValueError("joint matrix must be rectangular")
    row_marg = [sum(row) for row in joint_probs]
    col_marg = [sum(joint_probs[i][j] for i in range(rows)) for j in range(cols)]
    return row_marg, col_marg

def check_independence(joint_probs):
    row_marg, col_marg = joint_to_marginals(joint_probs)
    for i in range(len(joint_probs)):
        for j in range(len(joint_probs[0])):
            expected = row_marg[i] * col_marg[j]
            if abs(joint_probs[i][j] - expected) > 1e-9:
                return False
    return True

def sample_bernoulli(p, rng=None):
    if rng is None:
        rng = random
    if p < 0.0 or p > 1.0:
        raise ValueError("p must be in [0, 1]")
    return 1 if rng.random() < p else 0

def sample_categorical(probs, rng=None):
    if rng is None:
        rng = random
    if abs(sum(probs) - 1.0) > 1e-9:
        raise ValueError("probabilities must sum to 1")
    if any(p < 0.0 for p in probs):
        raise ValueError("probabilities must be non-negative")
    r = rng.random()
    cum = 0.0
    for i, p in enumerate(probs):
        cum += p
        if r < cum:
            return i
    return len(probs) - 1

def sample_normal_box_muller(mu, sigma, rng=None):
    if rng is None:
        rng = random
    if sigma <= 0:
        raise ValueError("sigma must be > 0")
    u1 = rng.random()
    while u1 == 0.0:
        u1 = rng.random()
    u2 = rng.random()
    z0 = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return mu + z0 * sigma

def sample_exponential(lam, rng=None):
    if rng is None:
        rng = random
    if lam <= 0:
        raise ValueError("lambda must be > 0")
    u = rng.random()
    if u >= 1.0:
        raise ValueError("u must be < 1.0")
    return -math.log(1.0 - u) / lam

def softmax(logits):
    if not logits:
        raise ValueError("logits must be non-empty")
    m = max(logits)
    exps = [math.exp(x - m) for x in logits]
    s = sum(exps)
    return [e / s for e in exps]

def log_softmax(logits):
    if not logits:
        raise ValueError("logits must be non-empty")
    m = max(logits)
    shifted = [x - m for x in logits]
    log_sum_exp = math.log(sum(math.exp(x) for x in shifted))
    return [x - log_sum_exp for x in shifted]

def cross_entropy_loss(logits, target):
    if target < 0 or target >= len(logits):
        raise ValueError("target index out of range")
    log_probs = log_softmax(logits)
    return -log_probs[target]

def sequence_log_prob(log_probs):
    if not log_probs:
        return 0.0
    return sum(log_probs)

def demonstrate_clt(n_samples=1000, rng=None):
    if rng is None:
        rng = random
    if n_samples <= 0:
        raise ValueError("n_samples must be positive")
    means = []
    for _ in range(n_samples):
        samples = [rng.random() for _ in range(30)]
        means.append(sum(samples) / len(samples))
    return means
