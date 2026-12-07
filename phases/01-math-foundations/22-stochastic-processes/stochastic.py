import numpy as np

def random_walk_1d(n_steps, seed=None):
    if n_steps < 0: raise ValueError("n_steps must be non-negative")
    rng = np.random.default_rng(seed)
    steps = rng.choice([-1, 1], size=n_steps)
    return np.concatenate(([0], np.cumsum(steps)))

def random_walk_2d(n_steps, seed=None):
    if n_steps < 0: raise ValueError("n_steps must be non-negative")
    rng = np.random.default_rng(seed)
    steps = rng.choice([-1, 1], size=(n_steps, 2))
    walk = np.zeros((n_steps + 1, 2))
    walk[1:] = np.cumsum(steps, axis=0)
    return walk

class MarkovChain:
    def __init__(self, P, state_names=None):
        self.P = np.array(P, dtype=float)
        if self.P.ndim != 2 or self.P.shape[0] != self.P.shape[1]:
            raise ValueError("P must be a square matrix")
        if np.any(self.P < 0) or not np.allclose(self.P.sum(axis=1), 1):
            raise ValueError("P must be a valid stochastic matrix")
        self.n_states = self.P.shape[0]
        self.state_names = state_names or list(range(self.n_states))

    def step(self, state, seed=None):
        if state < 0 or state >= self.n_states: raise ValueError("Invalid state")
        rng = np.random.default_rng(seed)
        return rng.choice(self.n_states, p=self.P[state])

    def simulate(self, start_state, n_steps, seed=None):
        if start_state < 0 or start_state >= self.n_states: raise ValueError("Invalid start_state")
        rng = np.random.default_rng(seed)
        states = [start_state]
        current = start_state
        for _ in range(n_steps):
            current = rng.choice(self.n_states, p=self.P[current])
            states.append(current)
        return np.array(states)

    def stationary_distribution(self, method="eigen"):
        if method == "eigen":
            vals, vecs = np.linalg.eig(self.P.T)
            idx = np.argmin(np.abs(vals - 1.0))
            vec = np.real(vecs[:, idx])
            vec = np.abs(vec)
            return vec / np.sum(vec)
        elif method == "power":
            pi = np.ones(self.n_states) / self.n_states
            for _ in range(1000):
                pi_new = pi @ self.P
                if np.linalg.norm(pi_new - pi) < 1e-6:
                    return pi_new
                pi = pi_new
            return pi
        else:
            raise ValueError("Unknown method")

def spectral_gap(P):
    vals = np.linalg.eigvals(P)
    vals = np.sort(np.abs(vals))[::-1]
    if len(vals) < 2: return 1.0
    return 1.0 - vals[1]

def langevin_dynamics(grad_U, x0, dt, temperature, n_steps, seed=None):
    if dt <= 0: raise ValueError("dt must be > 0")
    if n_steps < 0: raise ValueError("n_steps must be non-negative")
    rng = np.random.default_rng(seed)
    x = np.array(x0, dtype=float)
    traj = [x.copy()]
    for _ in range(n_steps):
        noise = rng.normal(0, np.sqrt(2 * temperature * dt), size=x.shape)
        x = x - grad_U(x) * dt + noise
        traj.append(x.copy())
    return np.array(traj)

def metropolis_hastings(target_log_prob, proposal_std, x0, n_samples, seed=None):
    if proposal_std <= 0: raise ValueError("proposal_std must be > 0")
    if n_samples <= 0: raise ValueError("n_samples must be > 0")
    rng = np.random.default_rng(seed)
    x = np.array(x0, dtype=float)
    samples = []
    accepted = 0
    current_lp = target_log_prob(x)
    for _ in range(n_samples):
        x_prop = x + rng.normal(0, proposal_std, size=x.shape)
        prop_lp = target_log_prob(x_prop)
        if np.log(rng.uniform()) < (prop_lp - current_lp):
            x = x_prop
            current_lp = prop_lp
            accepted += 1
        samples.append(x.copy())
    return np.array(samples), accepted / n_samples

def diffusion_forward(x0, betas, noise=None, seed=None):
    if np.any((betas < 0) | (betas > 1)): raise ValueError("betas must be in [0, 1]")
    rng = np.random.default_rng(seed)
    x0_arr = np.array(x0, dtype=float)  # FIX: Convert list to numpy array first
    if noise is None: noise = rng.normal(size=(len(betas),) + x0_arr.shape)
    x = x0_arr.copy()
    traj = [x.copy()]
    for i, beta in enumerate(betas):
        x = np.sqrt(1 - beta) * x + np.sqrt(beta) * noise[i]
        traj.append(x.copy())
    return np.array(traj)

def diffusion_denoise(xt, alpha_bar, noise):
    if alpha_bar <= 0 or alpha_bar > 1: raise ValueError("alpha_bar must be in (0, 1]")
    return (xt - np.sqrt(1 - alpha_bar) * noise) / np.sqrt(alpha_bar)