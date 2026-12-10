import math
import random


def sample_uniform(a, b, rng):
    '''Sample uniformly from [a, b).'''
    if a >= b:
        raise ValueError("a must be < b")
    return a + (b - a) * rng.random()


def sample_exponential_inverse_cdf(lam, rng):
    '''Sample Exponential(lam) using inverse CDF.'''
    if lam <= 0:
        raise ValueError("lam must be > 0")
    u = rng.random()
    while u == 0.0:
        u = rng.random()
    return -math.log(1.0 - u) / lam


def sample_cauchy_inverse_cdf(x0, gamma, rng):
    '''Sample Cauchy(x0, gamma) using inverse CDF.'''
    if gamma <= 0:
        raise ValueError("gamma must be > 0")
    u = rng.random()
    while u == 0.0 or u == 1.0:
        u = rng.random()
    return x0 + gamma * math.tan(math.pi * (u - 0.5))


def sample_categorical(probs, rng):
    '''Sample a categorical distribution given a probability vector.'''
    if not probs:
        raise ValueError("probs must be non-empty")
    if any((not math.isfinite(p) or p < 0.0) for p in probs):
        raise ValueError("probs must be finite and non-negative")
    total = sum(probs)
    if total <= 0.0:
        raise ValueError("probs must sum to > 0")
    u = rng.random() * total
    cum = 0.0
    for i, p in enumerate(probs):
        cum += p
        if u <= cum:
            return i
    return len(probs) - 1


def rejection_sample(target_density, proposal_sampler, proposal_density, M, rng, max_attempts=10000):
    '''Rejection sampling for arbitrary target density bounded by M * proposal.'''
    if M <= 0:
        raise ValueError("M must be > 0")
    for _ in range(max_attempts):
        x = proposal_sampler(rng)
        q = proposal_density(x)
        if q <= 0:
            raise ValueError("proposal_density must be > 0 on proposed sample")
        u = rng.random()
        if u * M * q <= target_density(x):
            return x
    raise RuntimeError("rejection_sample exceeded max_attempts")


def importance_sampling_estimate(f, target_density, proposal_sampler, proposal_density, n_samples, rng):
    '''Ordinary importance sampling estimator of E_p[f] = E_q[f(x) * p(x) / q(x)].'''
    if n_samples <= 0:
        raise ValueError("n_samples must be > 0")
    total = 0.0
    for _ in range(n_samples):
        x = proposal_sampler(rng)
        q = proposal_density(x)
        if q <= 0:
            raise ValueError("proposal_density must be > 0")
        w = target_density(x) / q
        if not math.isfinite(w):
            raise ValueError("non-finite importance weight")
        total += w * f(x)
    return total / n_samples


def self_normalized_importance_sampling(f, target_density, proposal_sampler, proposal_density, n_samples, rng):
    '''Self-normalized importance sampling estimator for unnormalized target density.'''
    if n_samples <= 0:
        raise ValueError("n_samples must be > 0")
    num = 0.0
    den = 0.0
    for _ in range(n_samples):
        x = proposal_sampler(rng)
        q = proposal_density(x)
        if q <= 0:
            raise ValueError("proposal_density must be > 0")
        w = target_density(x) / q
        if not math.isfinite(w):
            raise ValueError("non-finite importance weight")
        num += w * f(x)
        den += w
    if den <= 0.0 or not math.isfinite(den):
        raise ValueError("total importance weight must be finite and > 0")
    return num / den


def monte_carlo_pi(n_samples, rng):
    '''Estimate pi via Monte Carlo unit square integration.'''
    if n_samples <= 0:
        raise ValueError("n_samples must be > 0")
    inside = 0
    for _ in range(n_samples):
        x = rng.random() * 2.0 - 1.0
        y = rng.random() * 2.0 - 1.0
        if x * x + y * y <= 1.0:
            inside += 1
    return 4.0 * inside / n_samples


def monte_carlo_integral(f, a, b, n_samples, rng):
    '''Estimate integral of f over [a, b] via Monte Carlo (O(1/sqrt(N)) SE).'''
    if n_samples <= 0:
        raise ValueError("n_samples must be > 0")
    if not (math.isfinite(a) and math.isfinite(b)) or a >= b:
        raise ValueError("require finite a < b")
    total = 0.0
    for _ in range(n_samples):
        x = a + (b - a) * rng.random()
        total += f(x)
    return (b - a) * total / n_samples


def metropolis_hastings(target_density, init, n_samples, proposal_std, rng):
    '''Metropolis-Hastings sampler with Gaussian random walk in log-space.'''
    if n_samples <= 0:
        raise ValueError("n_samples must be > 0")
    if proposal_std <= 0:
        raise ValueError("proposal_std must be > 0")
    samples = [init]
    current = init
    cur_p = target_density(current)
    if cur_p <= 0:
        raise ValueError("initial state must have positive target density")
    for _ in range(n_samples - 1):
        proposal = current + rng.gauss(0.0, proposal_std)
        prop_p = target_density(proposal)
        if prop_p > 0.0:
            log_alpha = math.log(prop_p) - math.log(cur_p)
            if log_alpha >= 0.0 or math.log(max(rng.random(), 1e-300)) < log_alpha:
                current = proposal
                cur_p = prop_p
        samples.append(current)
    return samples


def gibbs_sampling_2d(cond_x_given_y, cond_y_given_x, init, n_samples, rng):
    '''Gibbs sampler for 2D distribution given conditional samplers.'''
    if n_samples <= 0:
        raise ValueError("n_samples must be > 0")
    samples = []
    x, y = init
    for _ in range(n_samples):
        x = cond_x_given_y(y, rng)
        y = cond_y_given_x(x, rng)
        samples.append((x, y))
    return samples


def softmax(logits):
    '''Numerically stable softmax.'''
    if not logits:
        raise ValueError("logits must be non-empty")
    m = max(logits)
    exps = [math.exp(l - m) for l in logits]
    total = sum(exps)
    return [e / total for e in exps]


def temperature_sample(logits, temperature, rng):
    '''Sample from softmax(logits / temperature).'''
    if temperature <= 0:
        raise ValueError("temperature must be > 0")
    scaled = [l / temperature for l in logits]
    probs = softmax(scaled)
    return sample_categorical(probs, rng)


def top_k_sample(logits, k, rng):
    '''Top-k sampling with deterministic index tie-breaking.'''
    if k <= 0 or k > len(logits):
        raise ValueError("k must be in [1, len(logits)]")
    indexed = sorted(enumerate(logits), key=lambda p: (-p[1], p[0]))[:k]
    top_idx = [i for i, _ in indexed]
    top_logits = [l for _, l in indexed]
    probs = softmax(top_logits)
    pick = sample_categorical(probs, rng)
    return top_idx[pick]


def top_p_sample(logits, p, rng):
    '''Nucleus (top-p) sampling.'''
    if p <= 0 or p > 1:
        raise ValueError("p must be in (0, 1]")
    probs_all = softmax(logits)
    indexed = sorted(enumerate(logits), key=lambda q: (-q[1], q[0]))
    cumulative = 0.0
    selected = []
    for i, _ in indexed:
        selected.append(i)
        cumulative += probs_all[i]
        if cumulative >= p:
            break
    sel_logits = [logits[i] for i in selected]
    probs = softmax(sel_logits)
    pick = sample_categorical(probs, rng)
    return selected[pick]


def reparam_sample(mu, sigma, rng):
    '''Reparameterization trick: sample mu + sigma * epsilon.'''
    if sigma < 0:
        raise ValueError("sigma must be >= 0")
    eps = rng.gauss(0.0, 1.0)
    return mu + sigma * eps


def reparam_gradient(x, mu, sigma):
    '''Analytic gradient of reparameterized sample w.r.t. (mu, sigma).'''
    if sigma <= 0:
        raise ValueError("sigma must be > 0")
    grad_mu = 1.0
    grad_sigma = (x - mu) / sigma
    return grad_mu, grad_sigma


def gumbel_sample(rng):
    '''Sample from standard Gumbel(0, 1).'''
    u = rng.random()
    while u == 0.0 or u == 1.0:
        u = rng.random()
    return -math.log(-math.log(u))


def gumbel_softmax(logits, temperature, rng):
    '''Gumbel-Softmax relaxation with temperature.'''
    if temperature <= 0:
        raise ValueError("temperature must be > 0")
    perturbed = [logits[i] + gumbel_sample(rng) for i in range(len(logits))]
    scaled = [v / temperature for v in perturbed]
    return softmax(scaled)


def stratified_sample_1d(a, b, n_strata, rng):
    '''Stratified sampling of [a, b] into n_strata equal-width strata.'''
    if n_strata <= 0:
        raise ValueError("n_strata must be > 0")
    if a >= b:
        raise ValueError("a must be < b")
    width = (b - a) / n_strata
    out = []
    for i in range(n_strata):
        lo = a + i * width
        u = rng.random()
        out.append(lo + u * width)
    return out


def ddpm_forward_step(x0, beta, rng):
    '''DDPM forward diffusion step: x_t = sqrt(alpha) * x0 + sqrt(beta) * eps.'''
    if beta < 0 or beta > 1:
        raise ValueError("beta must be in [0, 1]")
    alpha = 1.0 - beta
    eps = rng.gauss(0.0, 1.0)
    xt = math.sqrt(alpha) * x0 + math.sqrt(beta) * eps
    return xt, eps
