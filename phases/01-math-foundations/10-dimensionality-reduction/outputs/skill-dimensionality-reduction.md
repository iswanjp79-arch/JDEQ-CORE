# SKILL: DIMENSIONALITY REDUCTION

## 1. Purpose
Panduan pemilihan metode reduksi dimensi untuk Phase 01 Lesson 10.

## 2. Method Selection
- **PCA**: Best for linear dimensionality reduction. Fast, deterministic, interpretable. Use when variance is a good proxy for information.
- **Kernel PCA**: Use when data has non-linear structures and linear PCA fails to capture variance effectively.
- **t-SNE**: Best for visualization of high-dimensional data in 2D/3D. Preserves local structure. Not recommended for general feature extraction.
- **UMAP**: Fast, scalable, preserves both local and global structure. Good for visualization and general non-linear dimensionality reduction.

## 3. Hyperparameter Tuning
- **n_components**: Balance between information retention (variance) and computational efficiency.
- **Perplexity (t-SNE)**: Typically between 5 and 50. Smaller values focus on local structure.
- **n_neighbors (UMAP)**: Controls the balance between local and global structure (default 15).
- **gamma (Kernel PCA)**: Tuning parameter for RBF kernel; higher gamma means tighter decision boundaries.