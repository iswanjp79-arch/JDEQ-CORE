# Skill: Bayesian Reasoning Engine

This skill documents the pure-Python Bayesian inference engine built in Lesson 07.

## Core Concepts
- **Prior**: Baseline belief before new evidence.
- **Likelihood**: Probability of observing the evidence given the hypothesis.
- **Evidence**: Total probability of observing the evidence under all hypotheses.
- **Posterior**: Updated belief after incorporating evidence.

## Bayes Theorem
`P(H|E) = (P(E|H) * P(H)) / P(E)`
`P(E) = P(E|H)*P(H) + P(E|~H)*P(~H)`

## Base-Rate Fallacy
A high likelihood of evidence given a rare hypothesis does not imply a high posterior if the prior is extremely low. The evidence denominator includes the false positive rate of the alternative hypothesis.

## Naive Bayes Classifier
- Assumes conditional independence between features given the class.
- Uses Laplace smoothing to handle unseen features.
- Computes log-probabilities to avoid underflow.
- Log-sum-exp is used to normalize the log-probabilities.

## MLE vs MAP
- **MLE**: Maximum Likelihood Estimate. Uses only data. `p = k/n`.
- **MAP**: Maximum A Posteriori. Incorporates a prior. For Beta-Binomial with posterior `Beta(a', b')`, the mode is `(a'-1)/(a'+b'-2)` when `a'>1` and `b'>1`. If the posterior is uniform or has multiple modes, it raises an error.

## Beta-Binomial Sequential Update
Prior `Beta(a, b)` + `s` successes + `f` failures -> Posterior `Beta(a+s, b+f)`. Sequential updates are commutative with batch updates.

## Monte Carlo Estimation
Used for A/B testing to estimate `P(B > A)`. Inject a seeded `random.Random` for reproducible results.

## MICO-JDEQ Architectural Correlation
- **Human Authority**: Posterior probabilities are informational and never authorize actions; L0 retains final authority.
- **Belief-State Evolution**: `Prior(t) -> Evidence(t) -> Posterior(t) -> Prior(t+1)`, aligning with world-model concepts like BB-WM.
- **Simulative Reasoning**: Monte Carlo supports SiRA-style planning by estimating outcome probabilities before action.
- **Neuro-Symbolic Verification**: Probabilistic models are paired with deterministic unit tests (FormalJudge/NSVIF style) to ensure correctness before any decision.

## Lineage and Locks
- INV-1..INV-6 (MJD-POSTMORTEM-TC095) locked at PowerShell executor level.
- LOCK-G: `git status --porcelain -uall` required for individual untracked file listing.
- LOCK-F: IEEE-754 float-safe assertion via `assertAlmostEqual(..., places=9)`.
