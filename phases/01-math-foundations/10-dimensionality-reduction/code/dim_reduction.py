"""Educational, standard-library PCA implementation for Phase 01 Lesson 10."""
from __future__ import annotations
import math

class PCA:
    def __init__(self, n_components: int = 2):
        self.n_components = n_components
        self.mean = None
        self.components = None
        self.explained_variance = None

    def fit(self, X: list[list[float]]) -> 'PCA':
        n_samples = len(X)
        n_features = len(X[0]) if n_samples > 0 else 0
        if n_samples == 0 or n_features == 0:
            raise ValueError("Empty dataset provided to PCA.fit.")
        
        self.mean = [sum(col) / n_samples for col in zip(*X)]
        X_centered = [[x[i] - self.mean[i] for i in range(n_features)] for x in X]

        cov = [[0.0] * n_features for _ in range(n_features)]
        for i in range(n_features):
            for j in range(i, n_features):
                val = sum(X_centered[k][i] * X_centered[k][j] for k in range(n_samples)) / max(1, n_samples - 1)
                cov[i][j] = val
                cov[j][i] = val

        def dot(u, v): return sum(a * b for a, b in zip(u, v))
        def norm(v): return math.sqrt(dot(v, v))
        def normalize(v):
            n = norm(v)
            return [x / n for x in v] if n > 0 else v

        n_comp = min(self.n_components, n_features)
        self.components = []
        self.explained_variance = []
        cov_copy = [row[:] for row in cov]

        for _ in range(n_comp):
            v = [float(i + 1) for i in range(n_features)]
            v = normalize(v)
            for _ in range(100):
                v_next = [sum(cov_copy[i][j] * v[j] for j in range(n_features)) for i in range(n_features)]
                v_next = normalize(v_next)
                if abs(dot(v, v_next) - 1.0) < 1e-9:
                    break
                v = v_next
            
            eigenvalue = dot(v, [sum(cov_copy[i][j] * v[j] for j in range(n_features)) for i in range(n_features)])
            self.components.append(v)
            self.explained_variance.append(eigenvalue)

            for i in range(n_features):
                for j in range(n_features):
                    cov_copy[i][j] -= eigenvalue * v[i] * v[j]

        return self

    def transform(self, X: list[list[float]]) -> list[list[float]]:
        if self.mean is None or self.components is None:
            raise ValueError("PCA not fitted yet.")
        X_centered = [[x[i] - self.mean[i] for i in range(len(self.mean))] for x in X]
        return [[sum(x_centered[k] * self.components[c][k] for k in range(len(self.mean))) for c in range(len(self.components))] for x_centered in X_centered]

    def fit_transform(self, X: list[list[float]]) -> list[list[float]]:
        return self.fit(X).transform(X)

    def inverse_transform(self, Z: list[list[float]]) -> list[list[float]]:
        if self.mean is None or self.components is None:
            raise ValueError("PCA not fitted yet.")
        return [[sum(Z[k][c] * self.components[c][i] for c in range(len(self.components))) + self.mean[i] for i in range(len(self.mean))] for k in range(len(Z))]

    def reconstruction_error(self, X: list[list[float]]) -> float:
        X_reconstructed = self.inverse_transform(self.transform(X))
        mse = sum((x - x_r) ** 2 for row, row_r in zip(X, X_reconstructed) for x, x_r in zip(row, row_r)) / (len(X) * len(X[0]))
        return mse

if __name__ == "__main__":
    print("PCA module ready.")