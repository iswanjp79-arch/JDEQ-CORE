# SKILL: SINGULAR VALUE DECOMPOSITION

## 1. Purpose
Panduan pemilihan metode SVD untuk Phase 01 Lesson 11.

## 2. Method Selection
- **Full SVD**: Best for exact factorization. Use when computational resources permit and all singular values are needed.
- **Truncated SVD / Power Iteration**: Best for large sparse matrices and low-rank approximations. Matrix-free power iteration avoids explicit $A^T A$ computation.
- **Pseudoinverse (Moore-Penrose)**: Use for solving linear systems that are rank-deficient or non-square.
- **PCA via SVD**: Standard approach for dimensionality reduction on centered data.
- **LSA (Latent Semantic Analysis)**: Use SVD on term-document matrices to uncover latent semantic structures.

## 3. Hyperparameter Tuning
- **k (rank)**: Balance between information retention and noise reduction.
- **tolerance**: Determines convergence criteria for power iteration.