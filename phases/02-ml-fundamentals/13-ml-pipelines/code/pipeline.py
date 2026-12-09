import math
import random
import hashlib
import pickle
import statistics
import json
import sys

HAS_SKLEARN = False
try:
    from sklearn.base import BaseEstimator, TransformerMixin
    from sklearn.model_selection import KFold
    from sklearn.metrics import mean_squared_error
    HAS_SKLEARN = True
except ImportError:
    class BaseEstimator: pass
    class TransformerMixin: pass

def set_seed(seed=42):
    random.seed(seed)

class CustomTransformer(BaseEstimator, TransformerMixin):
    def __init__(self):
        self.mean_ = None
        self.std_ = None

    def fit(self, X, y=None):
        if not X: raise ValueError("Empty X")
        n = len(X)
        self.mean_ = sum(X) / n
        variance = sum((x - self.mean_) ** 2 for x in X) / n
        self.std_ = math.sqrt(variance)
        if self.std_ == 0.0: self.std_ = 1.0
        return self

    def transform(self, X):
        if self.mean_ is None or self.std_ is None:
            raise ValueError("Must fit before transform")
        return [(x - self.mean_) / self.std_ for x in X]

    def fit_transform(self, X, y=None):
        return self.fit(X, y).transform(X)

class PipelineFromScratch:
    def __init__(self, steps):
        self.steps = steps

    def fit(self, X, y):
        X_curr = X
        for name, trans in self.steps[:-1]:
            X_curr = trans.fit_transform(X_curr)
        self.steps[-1][1].fit(X_curr, y)
        return self

    def predict(self, X):
        X_curr = X
        for name, trans in self.steps[:-1]:
            X_curr = trans.transform(X_curr)
        return self.steps[-1][1].predict(X_curr)

class DummyEstimator(BaseEstimator):
    def fit(self, X, y):
        self.mean_y_ = sum(y) / len(y)
        return self
    def predict(self, X):
        return [self.mean_y_ for _ in X]

class ColumnTransformer(BaseEstimator):
    def __init__(self, num_cols, cat_cols):
        self.num_cols = num_cols
        self.cat_cols = cat_cols
        self.num_stats_ = {}
        self.cat_stats_ = {}

    def fit(self, X):
        for i in self.num_cols:
            col_data = [row[i] for row in X if row[i] is not None]
            if col_data:
                self.num_stats_[i] = (statistics.median(col_data), statistics.pstdev(col_data) or 1.0)
            else:
                self.num_stats_[i] = (0.0, 1.0)
                
        for i in self.cat_cols:
            col_data = [row[i] for row in X if row[i] is not None]
            if col_data:
                self.cat_stats_[i] = max(set(col_data), key=col_data.count)
            else:
                self.cat_stats_[i] = "missing"
        return self

    def transform(self, X):
        X_out = []
        for row in X:
            new_row = []
            for i in self.num_cols:
                val = row[i] if row[i] is not None else self.num_stats_[i][0]
                mean, std = self.num_stats_[i]
                new_row.append((val - mean) / std)
            for i in self.cat_cols:
                val = row[i] if row[i] is not None else self.cat_stats_[i]
                new_row.append(1.0 if val == self.cat_stats_[i] else 0.0)
            X_out.append(new_row)
        return X_out

def evaluate_model():
    set_seed(42)
    X = [[random.gauss(0, 1), random.gauss(5, 2), random.choice(["A", "B"]), random.choice(["X", "Y"])] for _ in range(100)]
    y = [row[0] * 2.0 + row[1] * 0.5 + (1.0 if row[2] == "A" else 0.0) + random.gauss(0, 0.1) for row in X]

    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    # CLEAN PIPELINE (Fit per fold)
    clean_scores = []
    for train_idx, test_idx in kf.split(X):
        X_train = [X[i] for i in train_idx]
        y_train = [y[i] for i in train_idx]
        X_test = [X[i] for i in test_idx]
        y_test = [y[i] for i in test_idx]

        ct = ColumnTransformer(num_cols=[0, 1], cat_cols=[2, 3])
        ct.fit(X_train)
        X_train_t = ct.transform(X_train)
        X_test_t = ct.transform(X_test)
        
        est = DummyEstimator()
        est.fit(X_train_t, y_train)
        preds = est.predict(X_test_t)
        
        mse = sum((p - t) ** 2 for p, t in zip(preds, y_test)) / len(y_test)
        clean_scores.append(mse)

    # LEAKY PIPELINE (Fit on full data before split)
    ct_leak = ColumnTransformer(num_cols=[0, 1], cat_cols=[2, 3])
    ct_leak.fit(X) # LEAKAGE!
    X_leaked = ct_leak.transform(X)
    
    leaky_scores = []
    for train_idx, test_idx in kf.split(X_leaked):
        X_train = [X_leaked[i] for i in train_idx]
        y_train = [y[i] for i in train_idx]
        X_test = [X_leaked[i] for i in test_idx]
        y_test = [y[i] for i in test_idx]
        
        est = DummyEstimator()
        est.fit(X_train, y_train)
        preds = est.predict(X_test)
        
        mse = sum((p - t) ** 2 for p, t in zip(preds, y_test)) / len(y_test)
        leaky_scores.append(mse)

    clean_mean = statistics.mean(clean_scores)
    leaky_mean = statistics.mean(leaky_scores)
    delta = leaky_mean - clean_mean

    # Serialization Test
    final_ct = ColumnTransformer(num_cols=[0, 1], cat_cols=[2, 3])
    final_ct.fit(X)
    pkl_bytes = pickle.dumps(final_ct)
    pkl_hash = hashlib.sha256(pkl_bytes).hexdigest()
    
    reloaded_ct = pickle.loads(pkl_bytes)
    test_sample = [[1.0, 5.0, "A", "X"]]
    pred_before = final_ct.transform(test_sample)
    pred_after = reloaded_ct.transform(test_sample)
    serialization_ok = (pred_before == pred_after)

    output = {
        "5_fold_CV_clean": clean_scores,
        "5_fold_CV_leaky": leaky_scores,
        "clean_mean": clean_mean,
        "leaky_mean": leaky_mean,
        "delta_leakage": delta,
        "serialization_hash": pkl_hash,
        "serialization_equal": serialization_ok
    }
    print(json.dumps(output, indent=2))

if __name__ == "__main__":
    evaluate_model()