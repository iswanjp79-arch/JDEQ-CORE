# Phase 01 Lesson 16: Sampling Methods ASI

## Objective
Implement 21 sampling methods from scratch (Python stdlib + TypeScript) that serve as foundational primitives for stochastic exploration, decoding, risk estimation, and generative modeling within MICO-JDEQ.

## MICO-JDEQ Role Mapping
- **Agent Policy Exploration**: softmax + temperature_sample + top_k/top_p
- **Monte Carlo Risk Estimation**: monte_carlo_pi / monte_carlo_integral / importance_sampling
- **Bayesian Inference**: metropolis_hastings + gibbs_sampling_2d
- **Differentiable Generative Models**: reparam_sample + gumbel_softmax
- **Diffusion Models**: ddpm_forward_step
- **Variance Reduction**: stratified_sample_1d

## REPO 4 Pyramids
1. Foundation (sampling math): inverse CDF, rejection, IS, MCMC
2. Infrastructure (Python stdlib + TS SeededRandom): 21 APIs, deterministic RNG
3. Application (decoding + estimation): softmax, top-k/p, temperature, gumbel
4. Governance (evidence & audit): SHA-256 manifest, L0 gate, isolated branch

## GITS 4 Engines
- Engine 1 (Ingest): logits, densities, proposal samplers
- Engine 2 (Transform): sample from arbitrary distribution
- Engine 3 (Verify): unit test distributions, mean, variance
- Engine 4 (Emit): SHA-256 evidence

## ASI Roadmap Weight
Contributes 100% to Phase 01 Lesson 16 learning objectives.

## Constraints
- No numpy / scipy / pandas (pure stdlib)
- Deterministic via `random.Random(seed)`
- Do NOT compress or mutate raw evidence (L4 Vault) — only derived telemetry
