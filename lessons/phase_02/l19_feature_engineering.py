import numpy as np

class FeatureEngineeringPipeline:
    def __init__(self, variance_threshold=1.0):
        self.variance_threshold = variance_threshold
        self.mean_ = None
        self.std_ = None
        self.mask_ = None

    def _validate(self, X):
        if not np.all(np.isfinite(X)):
            raise ValueError("Input contains NaN or Infinity")

    def fit(self, X):
        X = np.array(X, dtype=float)
        self._validate(X)
        self.mean_ = np.mean(X, axis=0)
        self.std_ = np.std(X, axis=0)
        self.std_[self.std_ == 0] = 1.0
        variances = np.var(X, axis=0)
        self.mask_ = (variances > self.variance_threshold).astype(int)
        return self

    def transform(self, X):
        X = np.array(X, dtype=float)
        self._validate(X)
        if self.mask_ is None: raise ValueError("Not fitted")
        X_scaled = (X - self.mean_) / self.std_
        X_final = X_scaled[:, self.mask_.astype(bool)]
        bin_index_str = ''.join(map(str, self.mask_))
        decimal_index = int(bin_index_str, 2) if len(bin_index_str) > 0 else 0
        return X_final, {"binary_mask": bin_index_str, "decimal_index": decimal_index}
