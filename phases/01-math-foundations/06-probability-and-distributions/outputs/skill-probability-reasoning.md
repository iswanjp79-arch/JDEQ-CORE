# Skill: Probability Reasoning Engine

This skill documents the pure-Python probability engine built in Lesson 06.

## Distribution Selection

- **Bernoulli**: Single binary trial (success/failure). Use `bernoulli_pmf(k, p)` with k in {0,1}.
- **Categorical**: Single trial with K outcomes. Use `categorical_pmf(k, probs)`.
- **Poisson**: Count of events in a fixed interval. Use `poisson_pmf(k, lam)`, supports lam = 0.
- **Uniform**: Constant density over [a, b]. Use `uniform_pdf(x, a, b)`.
- **Normal**: Continuous bell-shaped distribution (CLT limit). Use `normal_pdf(x, mu, sigma)`.
- **Exponential**: Time between events in a Poisson process. Use `exponential_pdf(x, lam)`.

## Numerical Stability

- **Log-Sum-Exp**: `log_softmax` implements shift-by-max to prevent overflow/underflow when computing log(softmax(logits)) over large logits.
- **Underflow Prevention**: `sequence_log_prob` sums log-probabilities directly, avoiding multiplicative underflow of long sequences (e.g., 1e-100 handled as sum of 50 x log(0.01) = -230.2585...).
- **Box-Muller**: Guards against log(0) by resampling u1 while u1 == 0.0.

## Domain Guards

All functions enforce strict domain checks (ValueError on invalid input):

- `factorial`: n must be a non-negative integer.
- `combinations`: n, k non-negative integers, k <= n.
- `conditional_probability`: p_b > 0, 0 <= p_a_and_b <= p_b.
- `bernoulli_pmf`: k in {0,1}, p in [0,1].
- `categorical_pmf`: probs non-empty, non-negative, sum = 1, k in range.
- `poisson_pmf`: k >= 0, lam >= 0, lam == 0 -> P(0)=1.0 else 0.0.
- `uniform_pdf`: b > a.
- `normal_pdf`: sigma > 0.
- `exponential_pdf`: lam > 0, x >= 0.
- `expected_value` / `variance`: non-empty, equal length, sum = 1.
- `sample_normal_box_muller`: sigma > 0, resamples u1 while u1 == 0.
- `sample_exponential`: lam > 0, u < 1.0.
- `softmax` / `log_softmax`: non-empty logits.
- `cross_entropy_loss`: target index in range.

## Deterministic Seeding

All sampling functions accept an optional `rng` parameter (defaults to Python stdlib `random`). Inject `random.Random(seed)` for 100% reproducible sequences.

## Central Limit Theorem Demonstration

`demonstrate_clt(n_samples, rng)` draws n_samples of (mean of 30 uniform samples) and returns the list. The empirical distribution of means converges toward a normal distribution as n_samples grows.

## Correlation to ASI (BB-WM / SiRA)

- **World Models (BB-WM)**: Probability distributions underpin state prediction, uncertainty quantification, and posterior sampling in world models.
- **Simulative Planning (SiRA)**: Sequence log-probabilities and cross-entropy losses score trajectories and plans under uncertainty.
- **Formal Audit (FormalJudge / NSVIF)**: Deterministic reproducibility via explicit rng seeding supports independent replication of any claimed metric.

## Lineage and Locks

- INV-1..INV-6 (MJD-POSTMORTEM-TC095-20261206) locked at PowerShell executor level.
- LOCK-G (MJD-POSTMORTEM-PATTERN-LOCK-20261206): `git status --porcelain -uall` required for individual untracked file listing.
- LOCK-F (IEEE-754 float-safe assertion): Test files must use `assertAlmostEqual(..., places=9)` for all floating-point list comparisons; `assertEqual` on float lists is forbidden.
