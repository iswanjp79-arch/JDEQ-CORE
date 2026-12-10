import numpy as np

class NearestCentroid:
    def __init__(self):
        self.centroids_ = None
        self.classes_ = None
    def fit(self, X, y):
        X, y = np.asarray(X), np.asarray(y)
        if X.ndim != 2 or y.ndim != 1 or X.shape[0] != y.shape[0]: raise ValueError("Shape mismatch")
        if not np.all(np.isfinite(X)): raise ValueError("Non-finite")
        self.classes_ = np.unique(y)
        if len(self.classes_) < 2: raise ValueError("Need >= 2 classes")
        self.centroids_ = np.array([X[y == c].mean(axis=0) for c in self.classes_])
        return self
    def predict(self, X):
        if self.centroids_ is None: raise ValueError("Not fitted")
        X = np.asarray(X)
        if X.ndim != 2 or X.shape[1] != self.centroids_.shape[1]: raise ValueError("Feature mismatch")
        dists = np.linalg.norm(X[:, np.newaxis, :] - self.centroids_[np.newaxis, :, :], axis=2)
        return self.classes_[np.argmin(dists, axis=1)]

def generate_synthetic_data(seed=42):
    rng = np.random.default_rng(seed)
    X0 = rng.normal([0, 0], 1.0, (100, 2))
    X1 = rng.normal([3, 3], 1.0, (100, 2))
    return np.vstack([X0, X1]), np.hstack([np.zeros(100), np.ones(100)])