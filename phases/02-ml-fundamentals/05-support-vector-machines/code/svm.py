import numpy as np

class LinearSVM:
    def __init__(self, learning_rate=0.01, lambda_param=0.01, n_iters=1000):
        if learning_rate <= 0: raise ValueError("learning_rate must be > 0")
        if lambda_param < 0: raise ValueError("lambda_param must be >= 0")
        if n_iters <= 0: raise ValueError("n_iters must be > 0")
        self.lr = learning_rate
        self.lambda_param = lambda_param
        self.n_iters = n_iters
        self.w = None
        self.b = None

    def fit(self, X, y):
        X = np.asarray(X, dtype=float)
        y = np.asarray(y, dtype=float)
        
        if X.ndim != 2: raise ValueError("X must be 2D")
        if y.ndim != 1: raise ValueError("y must be 1D")
        if X.shape[0] != y.shape[0]: raise ValueError("Shape mismatch")
        if not np.all(np.isfinite(X)): raise ValueError("X contains non-finite values")
        if not np.all(np.isin(y, [-1, 1])): raise ValueError("y must contain only -1 or 1")

        n_samples, n_features = X.shape
        self.w = np.zeros(n_features)
        self.b = 0.0

        for _ in range(self.n_iters):
            for idx, x_i in enumerate(X):
                condition = y[idx] * (np.dot(x_i, self.w) - self.b) >= 1
                if condition:
                    self.w -= self.lr * (2 * self.lambda_param * self.w)
                else:
                    self.w -= self.lr * (2 * self.lambda_param * self.w - np.dot(x_i, y[idx]))
                    self.b -= self.lr * y[idx]
        return self

    def predict(self, X):
        if self.w is None: raise ValueError("Model not fitted")
        X = np.asarray(X, dtype=float)
        if X.ndim != 2: raise ValueError("X must be 2D")
        if X.shape[1] != self.w.shape[0]: raise ValueError("Feature mismatch")
        
        approx = np.dot(X, self.w) - self.b
        return np.sign(approx)