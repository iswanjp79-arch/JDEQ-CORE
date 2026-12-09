# [TL1] Input Validation & Schema

import collections
import hashlib
import json
import math
import os
import pickle
import random
import tempfile
import unittest


def _validate_num(val, name):
    if isinstance(val, bool) or not isinstance(val, (int, float)): 
        raise TypeError(f"{name} must be numeric")
    if not math.isfinite(val): 
        raise ValueError(f"{name} must be finite")


def _check_X(X, allow_negative=False):
    if not X: 
        raise ValueError("X is empty")
    if not all(isinstance(row, (list, tuple)) and len(row) == len(X[0]) for row in X): 
        raise ValueError("X is ragged")
    for row in X:
        for val in row:
            _validate_num(val, "X value")
            if not allow_negative and val < 0: 
                raise ValueError("X must be non-negative")


def _check_y(X, y):
    if len(X) != len(y): 
        raise ValueError("X and y length mismatch")


# [TL2] & [TL3] NB Variants
class MultinomialNB:
    def __init__(self, alpha=1.0):
        if alpha <= 0: 
            raise ValueError("alpha must be > 0")
        self.alpha = alpha
        
    def fit(self, X, y):
        _check_X(X); _check_y(X, y)
        self.classes_ = list(set(y))
        self.class_count_ = collections.defaultdict(int)
        self.feature_count_ = {c: collections.defaultdict(float) for c in self.classes_}
        self.vocab_size_ = max(max(row) for row in X) + 1
        
        for i, label in enumerate(y):
            self.class_count_[label] += 1
            for f_idx, val in enumerate(X[i]):
                self.feature_count_[label][f_idx] += val
                
        self.class_log_prior_ = {}
        self.feature_log_prob_ = {}
        for c in self.classes_:
            self.class_log_prior_[c] = math.log(self.class_count_[c] / len(X))
            total_c = sum(self.feature_count_[c].values())
            self.feature_log_prob_[c] = {}
            for f in range(self.vocab_size_):
                count = self.feature_count_[c][f]
                prob = (count + self.alpha) / (total_c + self.alpha * self.vocab_size_)
                self.feature_log_prob_[c][f] = math.log(prob)
        return self

    def predict(self, X):
        _check_X(X)
        return [max(self.classes_, key=lambda c: self._joint_log_likelihood(row, c)) for row in X]
        
    def _joint_log_likelihood(self, row, c):
        jll = self.class_log_prior_[c]
        for f, val in enumerate(row):
            if val > 0:
                jll += val * self.feature_log_prob_[c].get(f, math.log(self.alpha / (sum(self.feature_count_[c].values()) + self.alpha * self.vocab_size_)))
        return jll

    def predict_proba(self, X):
        _check_X(X)
        res = []
        for row in X:
            jlls = [self._joint_log_likelihood(row, c) for c in self.classes_]
            m = max(jlls)
            exp_scores = [math.exp(j - m) for j in jlls]
            total = sum(exp_scores)
            res.append([e / total for e in exp_scores])
        return res


class BernoulliNB:
    def __init__(self, alpha=1.0):
        if alpha <= 0: 
            raise ValueError("alpha must be > 0")
        self.alpha = alpha
        
    def fit(self, X, y):
        _check_X(X); _check_y(X, y)
        for row in X:
            for val in row:
                if val not in (0, 1): 
                    raise ValueError("BernoulliNB requires binary features (0 or 1)")
        self.classes_ = list(set(y))
        self.class_count_ = collections.defaultdict(int)
        self.feature_count_ = {c: collections.defaultdict(float) for c in self.classes_}
        self.vocab_size_ = len(X[0])
        
        for i, label in enumerate(y):
            self.class_count_[label] += 1
            for f_idx, val in enumerate(X[i]):
                if val == 1: 
                    self.feature_count_[label][f_idx] += 1
                
        self.class_log_prior_ = {}
        self.feature_log_prob_ = {}
        for c in self.classes_:
            self.class_log_prior_[c] = math.log(self.class_count_[c] / len(X))
            self.feature_log_prob_[c] = {}
            n_c = self.class_count_[c]
            for f in range(self.vocab_size_):
                count = self.feature_count_[c][f]
                prob = (count + self.alpha) / (n_c + 2 * self.alpha)
                self.feature_log_prob_[c][f] = (math.log(prob), math.log(1.0 - prob))
        return self
        
    def predict(self, X):
        _check_X(X)
        res = []
        for row in X:
            jlls = []
            for c in self.classes_:
                jll = self.class_log_prior_[c]
                for f, val in enumerate(row):
                    p1, p0 = self.feature_log_prob_[c][f]
                    jll += p1 if val == 1 else p0
                jlls.append(jll)
            res.append(self.classes_[jlls.index(max(jlls))])
        return res


class GaussianNB:
    def __init__(self, var_smoothing=1e-9):
        if var_smoothing <= 0: 
            raise ValueError("var_smoothing must be > 0")
        self.var_smoothing = var_smoothing
        
    def fit(self, X, y):
        _check_X(X, allow_negative=True); _check_y(X, y)
        self.classes_ = list(set(y))
        self.theta_ = {}
        self.var_ = {}
        self.class_prior_ = {}
        
        for c in self.classes_:
            X_c = [X[i] for i in range(len(X)) if y[i] == c]
            self.theta_[c] = [sum(col)/len(X_c) for col in zip(*X_c)]
            self.var_[c] = [sum((x - m)**2 for x in col)/len(X_c) + self.var_smoothing for col, m in zip(zip(*X_c), self.theta_[c])]
            self.class_prior_[c] = len(X_c) / len(X)
        return self
        
    def predict(self, X):
        _check_X(X, allow_negative=True)
        res = []
        for row in X:
            jlls = []
            for c in self.classes_:
                jll = math.log(self.class_prior_[c])
                for f, val in enumerate(row):
                    var = self.var_[c][f]
                    jll += -0.5 * math.log(2 * math.pi * var) - ((val - self.theta_[c][f])**2) / (2 * var)
                jlls.append(jll)
            res.append(self.classes_[jlls.index(max(jlls))])
        return res


# [TL4] & [TL5] Metrics & Experiment
def accuracy_score(y_true, y_pred): 
    return sum(1 for t, p in zip(y_true, y_pred) if t == p) / len(y_true)

def confusion_matrix(y_true, y_pred, labels):
    matrix = {l1: {l2: 0 for l2 in labels} for l1 in labels}
    for t, p in zip(y_true, y_pred): 
        matrix[t][p] += 1
    return matrix

def precision_recall_f1(y_true, y_pred, labels):
    cm = confusion_matrix(y_true, y_pred, labels)
    res = {}
    for l in labels:
        tp = cm[l][l]
        fp = sum(cm[t][l] for t in labels if t != l)
        fn = sum(cm[l][p] for p in labels if p != l)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        res[l] = (prec, rec, f1)
    return res


def run_experiments():
    random.seed(42)
    results = {}
    
    X_text = [[random.randint(1, 5) if f < 10 else random.randint(0, 2) for f in range(20)] for _ in range(50)]
    y_text = [random.choice(['tech', 'sports']) for _ in range(50)]
    mnb = MultinomialNB(alpha=1.0).fit(X_text, y_text)
    preds_text = mnb.predict(X_text)
    results['Multinomial_Accuracy'] = accuracy_score(y_text, preds_text)
    
    X_bin = [[random.choice([0, 1]) for _ in range(10)] for _ in range(50)]
    y_bin = [random.choice(['A', 'B']) for _ in range(50)]
    bnb = BernoulliNB(alpha=1.0).fit(X_bin, y_bin)
    preds_bin = bnb.predict(X_bin)
    results['Bernoulli_Accuracy'] = accuracy_score(y_bin, preds_bin)
    
    X_gauss = []
    y_gauss = []
    for _ in range(50):
        c = random.choice(['C1', 'C2', 'C3'])
        offset = 0 if c == 'C1' else 2 if c == 'C2' else 4
        X_gauss.append([random.gauss(0, 1) + offset for _ in range(4)])
        y_gauss.append(c)
    gnb = GaussianNB().fit(X_gauss, y_gauss)
    preds_gauss = gnb.predict(X_gauss)
    results['Gaussian_Accuracy'] = accuracy_score(y_gauss, preds_gauss)
    
    alpha_scores = []
    for a in [0.01, 0.1, 1.0, 10.0, 100.0]:
        m = MultinomialNB(alpha=a).fit(X_text, y_text)
        alpha_scores.append((a, accuracy_score(y_text, m.predict(X_text))))
    results['Alpha_Sweep'] = alpha_scores

    mdl = MultinomialNB().fit(X_text, y_text)
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as f:
        pickle.dump(mdl, f)
        temp_path = f.name
    
    with open(temp_path, 'rb') as f:
        raw_bytes = f.read()
    mdl_hash = hashlib.sha256(raw_bytes).hexdigest()
    
    mdl_loaded = pickle.loads(raw_bytes)
    serialization_ok = (mdl.predict(X_text[:5]) == mdl_loaded.predict(X_text[:5]))
    os.remove(temp_path)
    
    results['Serialization_Hash'] = mdl_hash
    results['Serialization_Equal'] = serialization_ok
    
    return results


# [TL7] Unittest
class TestNB(unittest.TestCase):
    def test_multinomial(self):
        X = [[10, 1], [10, 2], [1, 10], [2, 10]]
        y = ['A', 'A', 'B', 'B']
        m = MultinomialNB().fit(X, y)
        self.assertEqual(m.predict([[10, 1]])[0], 'A')
        
    def test_bernoulli(self):
        X = [[1, 0], [1, 1], [0, 1], [0, 0]]; y = ['A', 'A', 'B', 'B']
        m = BernoulliNB().fit(X, y)
        self.assertEqual(m.predict([[1, 0]])[0], 'A')
        
    def test_gaussian(self):
        X = [[1.0, 2.0], [1.1, 2.1], [10.0, 20.0], [10.1, 20.1]]; y = ['A', 'A', 'B', 'B']
        m = GaussianNB().fit(X, y)
        self.assertEqual(m.predict([[1.0, 2.0]])[0], 'A')
        
    def test_invalid_alpha(self):
        with self.assertRaises(ValueError): MultinomialNB(alpha=0)
        with self.assertRaises(ValueError): BernoulliNB(alpha=-1)
        
    def test_invalid_var_smoothing(self):
        with self.assertRaises(ValueError): GaussianNB(var_smoothing=0)
        
    def test_negative_multinomial(self):
        with self.assertRaises(ValueError): MultinomialNB().fit([[-1, 2]], ['A'])
        
    def test_non_binary_bernoulli(self):
        with self.assertRaises(ValueError): BernoulliNB().fit([[2, 1]], ['A'])
        
    def test_ragged_input(self):
        with self.assertRaises(ValueError): MultinomialNB().fit([[1, 2], [1]], ['A', 'B'])
        
    def test_empty_input(self):
        with self.assertRaises(ValueError): MultinomialNB().fit([], [])
        
    def test_mismatch_length(self):
        with self.assertRaises(ValueError): MultinomialNB().fit([[1, 2]], ['A', 'B'])
        
    def test_predict_proba_sum(self):
        X = [[2, 1], [1, 2]]; y = ['A', 'B']
        m = MultinomialNB().fit(X, y)
        probs = m.predict_proba([[2, 1]])[0]
        self.assertAlmostEqual(sum(probs), 1.0, places=5)
        
    def test_nan_input(self):
        with self.assertRaises(ValueError): MultinomialNB().fit([[float('nan'), 1]], ['A'])


if __name__ == "__main__":
    print("=== [TL5] EXPERIMENT RESULTS ===")
    exp = run_experiments()
    print(json.dumps(exp, indent=2))
    print("\n=== [TL7] UNIT TESTS ===")
    unittest.main(argv=['first-arg-is-ignored'], exit=False, verbosity=2)