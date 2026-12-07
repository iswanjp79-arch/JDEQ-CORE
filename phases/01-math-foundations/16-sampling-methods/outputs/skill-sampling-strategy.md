# Skill: Sampling Strategy Chooser

## Overview
21 sampling methods implemented from scratch (Python & TypeScript), covering inverse CDF, rejection, importance sampling, MCMC, autoregressive decoding (temperature, top-k, top-p, gumbel), reparameterization, stratified sampling, and diffusion.

## Decision Matrix

| Use Case | Recommended Method |
|----------|--------------------|
| Uniform scalar | sample_uniform |
| Exponential (positive) | sample_exponential_inverse_cdf |
| Heavy-tailed continuous | sample_cauchy_inverse_cdf |
| Discrete distribution | sample_categorical |
| Arbitrary target density (bounded) | rejection_sample |
| Expectation under target | importance_sampling_estimate / self_normalized_importance_sampling |
| Numerical integration | monte_carlo_integral / monte_carlo_pi |
| Complex target posteriors | metropolis_hastings / gibbs_sampling_2d |
| Deterministic logits -> probabilities | softmax |
| Language model decoding | temperature_sample / top_k_sample / top_p_sample |
| Differentiable sampling (VAE) | reparam_sample + reparam_gradient |
| Categorical differentiable relaxation | gumbel_softmax |
| Variance reduction sampling | stratified_sample_1d |
| Diffusion forward process | ddpm_forward_step |

## Mathematical Assumptions
- All samplers require a seeded RNG for determinism.
- softmax must subtract max before exp to avoid overflow.
- Rejection sampling requires `M * q(x) >= p(x)` for all x in the support.
- Self-normalized IS works when target density is unknown up to a constant.
- Metropolis-Hastings must have a symmetric proposal (Gaussian) for simplicity.
- Top-k and top-p must have at least one token retained after truncation.

## Edge Cases
- Inverse CDF with `u == 0` or `u == 1` requires resampling.
- softmax on empty list raises ValueError.
- temperature <= 0 raises ValueError.
- p must be strictly in (0, 1].
- beta for DDPM must be in [0, 1].
- reparam_gradient requires sigma > 0.
