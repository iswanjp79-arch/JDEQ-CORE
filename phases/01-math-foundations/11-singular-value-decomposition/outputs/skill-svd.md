# Skill: Singular Value Decomposition

## Overview
SVD factorizes any matrix A into U * Sigma * V^T. Diagonal entries of Sigma are singular values sorted descending.

## Eckart-Young Theorem
Rank-k truncation minimizes ||A - A_k||_F among all rank-k matrices.

## Condition Number
kappa(A) = sigma_max / sigma_min. Large kappa indicates numerical instability.

## Applications
- Low-rank compression of telemetry matrices
- Noise reduction via rank-1 Hankel approximation
- Pseudoinverse for least squares
- PCA equivalence: right singular vectors are principal components
- Latent Semantic Analysis (LSA) for text retrieval
