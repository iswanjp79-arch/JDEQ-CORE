# [TL1] Input Validation & Schema
import hashlib
import importlib.util
import json
import math
import os
import pickle
import random
import tempfile
import unittest
from collections import defaultdict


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
        self.fitted_ = False

    def fit(self, X, y):
        _check_X(X)
        _check_y(X, y)
        self.classes_ = sorted(set(y))
        self.class_count_ = defaultdict(int)
        self.feature_count_ = {c: defaultdict(float) for c in self.classes_}
        self.vocab_size_ = len(X[0])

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
        self.fitted_ = True
        return self

    def _joint_log_likelihood(self, row, c):
        jll = self.class_log_prior_[c]
        total_c = sum(self.feature_count_[c].values())
        fallback_log_prob = math.log(
            self.alpha / (total_c + self.alpha * self.vocab_size_)
        )
        for f, val in enumerate(row):
            if val > 0:
                prob = self.feature_log_prob_[c].get(f, fallback_log_prob)
                jll += val * prob
        return jll

    def predict_log_proba(self, X):
        if not self.fitted_:
            raise ValueError("Model not fitted")
        _check_X(X)
        res = []
        for row in X:
            jlls = [self._joint_log_likelihood(row, c) for c in self.classes_]
            m = max(jlls)
            log_sum = m + math.log(sum(math.exp(j - m) for j in jlls))
            res.append([j - log_sum for j in jlls])
        return res

    def predict_proba(self, X):
        log_probs = self.predict_log_proba(X)
        return [[math.exp(lp) for lp in row] for row in log_probs]

    def predict(self, X):
        if not self.fitted_:
            raise ValueError("Model not fitted")
        _check_X(X)
        return [
            max(self.classes_, key=lambda c: self._joint_log_likelihood(row, c))
            for row in X
        ]


class BernoulliNB:
    def __init__(self, alpha=1.0):
        if alpha <= 0:
            raise ValueError("alpha must be > 0")
        self.alpha = alpha
        self.fitted_ = False

    def fit(self, X, y):
        _check_X(X)
        _check_y(X, y)
        for row in X:
            for val in row:
                if val not in (0, 1):
                    raise ValueError("BernoulliNB requires binary features (0 or 1)")
        self.classes_ = sorted(set(y))
        self.class_count_ = defaultdict(int)
        self.feature_count_ = {c: defaultdict(float) for c in self.classes_}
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
        self.fitted_ = True
        return self

    def _joint_log_likelihood(self, row, c):
        jll = self.class_log_prior_[c]
        for f, val in enumerate(row):
            p1, p0 = self.feature_log_prob_[c][f]
            jll += p1 if val == 1 else p0
        return jll

    def predict_log_proba(self, X):
        if not self.fitted_:
            raise ValueError("Model not fitted")
        _check_X(X)
        res = []
        for row in X:
            jlls = [self._joint_log_likelihood(row, c) for c in self.classes_]
            m = max(jlls)
            log_sum = m + math.log(sum(math.exp(j - m) for j in jlls))
            res.append([j - log_sum for j in jlls])
        return res

    def predict_proba(self, X):
        log_probs = self.predict_log_proba(X)
        return [[math.exp(lp) for lp in row] for row in log_probs]

    def predict(self, X):
        if not self.fitted_:
            raise ValueError("Model not fitted")
        _check_X(X)
        return [
            max(self.classes_, key=lambda c: self._joint_log_likelihood(row, c))
            for row in X
        ]


class GaussianNB:
    def __init__(self, var_smoothing=1e-9):
        if var_smoothing <= 0:
            raise ValueError("var_smoothing must be > 0")
        self.var_smoothing = var_smoothing
        self.fitted_ = False

    def fit(self, X, y):
        _check_X(X, allow_negative=True)
        _check_y(X, y)
        self.classes_ = sorted(set(y))
        self.theta_ = {}
        self.var_ = {}
        self.class_prior_ = {}

        for c in self.classes_:
            X_c = [X[i] for i in range(len(X)) if y[i] == c]
            self.theta_[c] = [sum(col) / len(X_c) for col in zip(*X_c)]
            self.var_[c] = [
                sum((x - m) ** 2 for x in col) / len(X_c) + self.var_smoothing
                for col, m in zip(zip(*X_c), self.theta_[c])
            ]
            self.class_prior_[c] = len(X_c) / len(X)
        self.fitted_ = True
        return self

    def _joint_log_likelihood(self, row, c):
        jll = math.log(self.class_prior_[c])
        for f, val in enumerate(row):
            var = self.var_[c][f]
            jll += -0.5 * math.log(2 * math.pi * var) - (
                (val - self.theta_[c][f]) ** 2
            ) / (2 * var)
        return jll

    def predict_log_proba(self, X):
        if not self.fitted_:
            raise ValueError("Model not fitted")
        _check_X(X, allow_negative=True)
        res = []
        for row in X:
            jlls = [self._joint_log_likelihood(row, c) for c in self.classes_]
            m = max(jlls)
            log_sum = m + math.log(sum(math.exp(j - m) for j in jlls))
            res.append([j - log_sum for j in jlls])
        return res

    def predict_proba(self, X):
        log_probs = self.predict_log_proba(X)
        return [[math.exp(lp) for lp in row] for row in log_probs]

    def predict(self, X):
        if not self.fitted_:
            raise ValueError("Model not fitted")
        _check_X(X, allow_negative=True)
        return [
            max(self.classes_, key=lambda c: self._joint_log_likelihood(row, c))
            for row in X
        ]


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
    for label in labels:
        tp = cm[label][label]
        fp = sum(cm[t][label] for t in labels if t != label)
        fn = sum(cm[label][p] for p in labels if p != label)
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = 2 * (prec * rec) / (prec + rec) if (prec + rec) > 0 else 0.0
        res[label] = (prec, rec, f1)
    return res


def run_experiments():
    random.seed(42)
    results = {}

    X_text = []
    y_text = []
    for _ in range(100):
        row_tech = [0.0] * 200
        for i in range(40):
            row_tech[i] = random.randint(1, 5)
        X_text.append(row_tech)
        y_text.append("technology")

        row_sports = [0.0] * 200
        for i in range(80, 120):
            row_sports[i] = random.randint(1, 5)
        X_text.append(row_sports)
        y_text.append("sports")

    mnb = MultinomialNB(alpha=1.0).fit(X_text, y_text)
    preds_text = mnb.predict(X_text)
    results["Multinomial_Accuracy"] = accuracy_score(y_text, preds_text)

    cm = confusion_matrix(y_text, preds_text, mnb.classes_)
    metrics = precision_recall_f1(y_text, preds_text, mnb.classes_)

    print("=== [TL5] MULTINOMIAL NB BENCHMARK ===")
    print("Confusion Matrix:", json.dumps(cm, indent=2))
    print("Macro Precision/Recall/F1:")
    macro_p = sum(m[0] for m in metrics.values()) / len(metrics)
    macro_r = sum(m[1] for m in metrics.values()) / len(metrics)
    macro_f1 = sum(m[2] for m in metrics.values()) / len(metrics)
    print(f"  Precision: {macro_p:.4f}, Recall: {macro_r:.4f}, F1: {macro_f1:.4f}")
    print("  Per-Class:", json.dumps(metrics, indent=2))

    if importlib.util.find_spec("sklearn.linear_model") is not None:
        print("Oracle: LogisticRegression module available.")
    else:
        print("SKIPPED_OPTIONAL_ORACLE_UNAVAILABLE: LogisticRegression not installed.")

    print("\n=== [TL5] ALPHA SWEEP ===")
    alpha_scores = []
    for a in [0.01, 0.1, 1.0, 10.0, 100.0]:
        m = MultinomialNB(alpha=a).fit(X_text, y_text)
        acc = accuracy_score(y_text, m.predict(X_text))
        alpha_scores.append((a, acc))
        print(f"  Alpha {a}: {acc:.4f}")
    results["Alpha_Sweep"] = alpha_scores

    return results


# [TL6] Serialization & Verification
def verify_serialization():
    X = [[1, 0], [1, 1], [0, 1], [0, 0]]
    y = ["A", "A", "B", "B"]
    mdl = BernoulliNB().fit(X, y)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as f:
        pickle.dump(mdl, f)
        temp_path = f.name

    with open(temp_path, "rb") as f:
        raw_bytes = f.read()
    mdl_hash = hashlib.sha256(raw_bytes).hexdigest()

    mdl_loaded = pickle.loads(raw_bytes)
    serialization_ok = mdl.predict(X) == mdl_loaded.predict(X)
    os.remove(temp_path)

    print("\n=== [TL6] SERIALIZATION CHECK ===")
    print(f"  Hash: {mdl_hash}")
    print(f"  Equal Predict: {serialization_ok}")
    return serialization_ok


# [TL7] Unittest (15 Tests)
class TestNB(unittest.TestCase):
    def test_multinomial_vocab_size(self):
        X = [[10, 0, 0, 0], [10, 0, 0, 0]]
        y = ["A", "B"]
        m = MultinomialNB().fit(X, y)
        self.assertEqual(m.vocab_size_, 4)

    def test_multinomial_predict(self):
        X = [[10, 1], [10, 2], [1, 10], [2, 10]]
        y = ["A", "A", "B", "B"]
        m = MultinomialNB().fit(X, y)
        self.assertEqual(m.predict([[10, 1]])[0], "A")

    def test_unfitted_predict(self):
        m = MultinomialNB()
        with self.assertRaises(ValueError):
            m.predict([[1, 2]])
        with self.assertRaises(ValueError):
            m.predict_proba([[1, 2]])

    def test_predict_log_proba(self):
        X = [[2, 1], [1, 2]]
        y = ["A", "B"]
        m = MultinomialNB().fit(X, y)
        log_probs = m.predict_log_proba([[2, 1]])[0]
        self.assertTrue(all(lp <= 0 for lp in log_probs))

    def test_predict_proba_sum(self):
        X = [[2, 1], [1, 2]]
        y = ["A", "B"]
        m = MultinomialNB().fit(X, y)
        probs = m.predict_proba([[2, 1]])[0]
        self.assertAlmostEqual(sum(probs), 1.0, places=5)

    def test_bernoulli(self):
        X = [[1, 0], [1, 1], [0, 1], [0, 0]]
        y = ["A", "A", "B", "B"]
        m = BernoulliNB().fit(X, y)
        self.assertEqual(m.predict([[1, 0]])[0], "A")

    def test_gaussian(self):
        X = [[1.0, 2.0], [1.1, 2.1], [10.0, 20.0], [10.1, 20.1]]
        y = ["A", "A", "B", "B"]
        m = GaussianNB().fit(X, y)
        self.assertEqual(m.predict([[1.0, 2.0]])[0], "A")

    def test_invalid_alpha(self):
        with self.assertRaises(ValueError):
            MultinomialNB(alpha=0)
        with self.assertRaises(ValueError):
            BernoulliNB(alpha=-1)

    def test_invalid_var_smoothing(self):
        with self.assertRaises(ValueError):
            GaussianNB(var_smoothing=0)

    def test_negative_multinomial(self):
        with self.assertRaises(ValueError):
            MultinomialNB().fit([[-1, 2]], ["A"])

    def test_non_binary_bernoulli(self):
        with self.assertRaises(ValueError):
            BernoulliNB().fit([[2, 1]], ["A"])

    def test_ragged_input(self):
        with self.assertRaises(ValueError):
            MultinomialNB().fit([[1, 2], [1]], ["A", "B"])

    def test_empty_input(self):
        with self.assertRaises(ValueError):
            MultinomialNB().fit([], [])

    def test_mismatch_length(self):
        with self.assertRaises(ValueError):
            MultinomialNB().fit([[1, 2]], ["A", "B"])

    def test_nan_input(self):
        with self.assertRaises(ValueError):
            MultinomialNB().fit([[float("nan"), 1]], ["A"])


if __name__ == "__main__":
    run_experiments()
    verify_serialization()
    print("\n=== [TL7] UNIT TESTS ===")
    unittest.main(argv=["first-arg-is-ignored"], exit=False, verbosity=2)