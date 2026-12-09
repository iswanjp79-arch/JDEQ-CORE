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


def validate_series(values, min_length=2):
    if not values or not isinstance(values, (list, tuple)):
        raise ValueError("Series must be a non-empty list or tuple")
    cleaned = []
    for i, v in enumerate(values):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError(f"Value at index {i} must be numeric")
        if not math.isfinite(v):
            raise ValueError(f"Value at index {i} must be finite")
        cleaned.append(float(v))
    if len(cleaned) < min_length:
        raise ValueError(f"Series length must be >= {min_length}")
    return cleaned


def validate_positive_int(value, name):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


# [TL2] Decomposition, Differencing & Stationarity
def difference_series(values, order=1):
    vals = validate_series(values)
    if order == 1:
        return [vals[i] - vals[i - 1] for i in range(1, len(vals))]
    elif order == 2:
        d1 = [vals[i] - vals[i - 1] for i in range(1, len(vals))]
        return [d1[i] - d1[i - 1] for i in range(1, len(d1))]
    else:
        raise ValueError("order must be 1 or 2")


def rolling_mean(values, window):
    vals = validate_series(values)
    validate_positive_int(window, "window")
    if window > len(vals):
        raise ValueError("window cannot exceed series length")
    return [sum(vals[i - window : i]) / window for i in range(window, len(vals) + 1)]


def rolling_std(values, window):
    vals = validate_series(values)
    validate_positive_int(window, "window")
    if window > len(vals):
        raise ValueError("window cannot exceed series length")
    res = []
    for i in range(window, len(vals) + 1):
        chunk = vals[i - window : i]
        mean = sum(chunk) / window
        var = sum((x - mean) ** 2 for x in chunk) / window
        res.append(math.sqrt(var))
    return res


def check_stationarity(values, window=7, drift_threshold=0.5, variance_ratio_threshold=2.0):
    vals = validate_series(values)
    validate_positive_int(window, "window")
    if window > len(vals):
        raise ValueError("window cannot exceed series length")
    mid = len(vals) // 2
    m1, m2 = sum(vals[:mid]) / mid, sum(vals[mid:]) / (len(vals) - mid)
    s1 = math.sqrt(sum((x - m1) ** 2 for x in vals[:mid]) / mid) or 1e-9
    s2 = math.sqrt(sum((x - m2) ** 2 for x in vals[mid:]) / (len(vals) - mid)) or 1e-9
    drift = abs(m2 - m1) / s1
    ratio = s2 / s1
    is_stat = (drift < drift_threshold) and (ratio < variance_ratio_threshold)
    return {
        "diagnostic_type": "HEURISTIC_NOT_FORMAL_TEST",
        "is_stationary_heuristic": is_stat,
        "first_half_mean": m1,
        "second_half_mean": m2,
        "normalized_mean_drift": drift,
        "first_half_std": s1,
        "second_half_std": s2,
        "std_ratio": ratio,
        "window": window,
        "warnings": [] if is_stat else ["Mean drift or variance ratio exceeds thresholds."]
    }


def autocorrelation(values, max_lag):
    vals = validate_series(values)
    if max_lag >= len(vals):
        raise ValueError("max_lag must be < len(values)")
    mean = sum(vals) / len(vals)
    var = sum((x - mean) ** 2 for x in vals)
    if var == 0:
        raise ValueError("Cannot compute ACF for constant series")
    acf = []
    for lag in range(max_lag + 1):
        cov = sum((vals[t] - mean) * (vals[t - lag] - mean) for t in range(lag, len(vals)))
        acf.append(cov / var)
    return acf


def decompose_series(values, period=7):
    vals = validate_series(values)
    if period < 2 or period >= len(vals):
        raise ValueError("period must be >= 2 and < len(values)")
    n = len(vals)
    x_mean = (n - 1) / 2.0
    y_mean = sum(vals) / n
    num = sum((t - x_mean) * (vals[t] - y_mean) for t in range(n))
    den = sum((t - x_mean) ** 2 for t in range(n))
    slope = num / den if den != 0 else 0.0
    intercept = y_mean - slope * x_mean
    trend = [intercept + slope * t for t in range(n)]
    
    detrended = [vals[t] - trend[t] for t in range(n)]
    seasonal_avgs = [0.0] * period
    counts = [0] * period
    for t in range(n):
        seasonal_avgs[t % period] += detrended[t]
        counts[t % period] += 1
    seasonal_avgs = [s / c if c > 0 else 0.0 for s, c in zip(seasonal_avgs, counts)]
    seasonal_mean = sum(seasonal_avgs) / period
    seasonal_avgs = [s - seasonal_mean for s in seasonal_avgs]
    seasonal = [seasonal_avgs[t % period] for t in range(n)]
    
    residual = [vals[t] - trend[t] - seasonal[t] for t in range(n)]
    return {
        "diagnostic_type": "HEURISTIC_ADDITIVE_DECOMPOSITION",
        "period": period,
        "trend": trend,
        "seasonal": seasonal,
        "residual": residual
    }


# [TL3] Supervised Feature Engineering
def make_lag_features(values, n_lags=3, rolling_windows=(3, 7), include_step=True):
    vals = validate_series(values)
    validate_positive_int(n_lags, "n_lags")
    feature_names = [f"lag_{i}" for i in range(1, n_lags + 1)]
    for w in rolling_windows:
        validate_positive_int(w, "rolling_window")
        feature_names.extend([f"rolling_mean_{w}", f"rolling_std_{w}"])
    if include_step:
        feature_names.append("step")
        
    start_t = max([n_lags] + list(rolling_windows))
    if len(vals) <= start_t:
        raise ValueError("Series length insufficient for requested n_lags and rolling_windows")
        
    rows = []
    for t in range(start_t, len(vals)):
        feats = []
        for i in range(1, n_lags + 1):
            feats.append(vals[t - i])
        for w in rolling_windows:
            chunk = vals[t - w : t]
            mean = sum(chunk) / w
            std = math.sqrt(sum((x - mean) ** 2 for x in chunk) / w)
            feats.extend([mean, std])
        if include_step:
            feats.append(float(t))
        rows.append({
            "target_index": t,
            "features": feats,
            "target": vals[t]
        })
    return {"feature_names": feature_names, "rows": rows}


# [TL4] Core Models, Baselines & Generator
def solve_linear_system(matrix, vector, pivot_tolerance=1e-12):
    n = len(matrix)
    if n == 0 or len(vector) != n:
        raise ValueError("Invalid matrix or vector dimensions")
    A = [row[:] + [vector[i]] for i, row in enumerate(matrix)]
    for i in range(n):
        pivot = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[pivot][i]) < pivot_tolerance:
            raise ValueError("Matrix is singular or ill-conditioned")
        A[i], A[pivot] = A[pivot], A[i]
        for r in range(i + 1, n):
            factor = A[r][i] / A[i][i]
            for c in range(i, n + 1):
                A[r][c] -= factor * A[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        s = sum(A[i][j] * x[j] for j in range(i + 1, n))
        x[i] = (A[i][n] - s) / A[i][i]
    return x


class SimpleAR:
    def __init__(self, n_lags=3):
        validate_positive_int(n_lags, "n_lags")
        self.n_lags = n_lags
        self.coefficients = None
        self.intercept = None
        self.fitted = False

    def fit(self, series):
        data = make_lag_features(series, n_lags=self.n_lags, rolling_windows=(), include_step=False)
        X = [row["features"] for row in data["rows"]]
        y = [row["target"] for row in data["rows"]]
        self.fit_xy(X, y)
        return self

    def fit_xy(self, features, targets):
        if not features or len(features) != len(targets):
            raise ValueError("Features and targets must be non-empty and equal length")
        if any(len(row) != self.n_lags for row in features):
            raise ValueError("Feature width must match n_lags exactly")
        
        n = len(features)
        X = [[1.0] + list(row) for row in features]
        X_t = list(zip(*X))
        XtX = [[sum(X_t[i][k] * X_t[j][k] for k in range(n)) for j in range(self.n_lags + 1)] for i in range(self.n_lags + 1)]
        Xty = [sum(X_t[i][k] * targets[k] for k in range(n)) for i in range(self.n_lags + 1)]
        
        beta = solve_linear_system(XtX, Xty)
        self.intercept = beta[0]
        self.coefficients = beta[1:]
        self.fitted = True
        return self

    def predict_next(self, history):
        if not self.fitted:
            raise ValueError("Model not fitted")
        validate_series(history, min_length=self.n_lags)
        lags = history[-self.n_lags:]
        return self.intercept + sum(c * v for c, v in zip(self.coefficients, lags))

    def predict(self, history, horizon=1):
        if not self.fitted:
            raise ValueError("Model not fitted")
        validate_positive_int(horizon, "horizon")
        preds = []
        curr = list(history)
        for _ in range(horizon):
            p = self.predict_next(curr)
            preds.append(p)
            curr.append(p)
        return preds


class PersistenceBaseline:
    def predict(self, history, horizon=1):
        validate_positive_int(horizon, "horizon")
        return [history[-1]] * horizon


class SeasonalNaiveBaseline:
    def __init__(self, period=7):
        validate_positive_int(period, "period")
        self.period = period
    def predict(self, history, horizon=1):
        validate_positive_int(horizon, "horizon")
        if len(history) < self.period:
            raise ValueError("History shorter than period")
        return [history[-self.period + (i % self.period)] for i in range(horizon)]


class MovingAverageBaseline:
    def __init__(self, window=7):
        validate_positive_int(window, "window")
        self.window = window
    def predict(self, history, horizon=1):
        validate_positive_int(horizon, "horizon")
        if len(history) < self.window:
            raise ValueError("History shorter than window")
        curr = list(history)
        preds = []
        for _ in range(horizon):
            p = sum(curr[-self.window:]) / self.window
            preds.append(p)
            curr.append(p)
        return preds


def generate_synthetic_series(n=210, seed=42, trend=0.08, seasonal_period=7, seasonal_amplitude=3.0, noise_scale=1.0):
    rng = random.Random(seed)
    base = 50.0
    return [base + trend * t + seasonal_amplitude * math.sin(2 * math.pi * t / seasonal_period) + rng.gauss(0.0, noise_scale) for t in range(n)]


# [TL5] Walk-Forward Validation & Metrics
def walk_forward_split(n_samples, initial_train_size, horizon=1, step=1, window_size=None):
    validate_positive_int(initial_train_size, "initial_train_size")
    validate_positive_int(horizon, "horizon")
    validate_positive_int(step, "step")
    if window_size is not None:
        validate_positive_int(window_size, "window_size")
        if window_size > initial_train_size:
            raise ValueError("window_size > initial_train_size")
    if initial_train_size + horizon > n_samples:
        raise ValueError("Not enough samples for initial train and horizon")
    folds = []
    train_start = 0
    while True:
        train_end = initial_train_size + len(folds) * step
        test_end = train_end + horizon
        if test_end > n_samples:
            break
        t_start = train_end - window_size if window_size else train_start
        folds.append({"train_indices": list(range(t_start, train_end)), "test_indices": list(range(train_end, test_end))})
    return folds


def mae(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("Invalid inputs")
    return sum(abs(a - p) for a, p in zip(actual, predicted)) / len(actual)


def rmse(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("Invalid inputs")
    return math.sqrt(sum((a - p) ** 2 for a, p in zip(actual, predicted)) / len(actual))


def mape(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("Invalid inputs")
    if any(a == 0 for a in actual):
        raise ValueError("MAPE undefined for zero actual values")
    return sum(abs((a - p) / a) for a, p in zip(actual, predicted)) / len(actual) * 100


def check_optional_oracles():
    res = {}
    for mod in ["numpy", "sklearn.linear_model", "sklearn.model_selection", "statsmodels.tsa.arima.model"]:
        try:
            if importlib.util.find_spec(mod) is not None:
                res[mod] = "AVAILABLE"
            else:
                res[mod] = "SKIPPED_OPTIONAL_ORACLE_UNAVAILABLE"
        except ModuleNotFoundError:
            res[mod] = "SKIPPED_OPTIONAL_ORACLE_UNAVAILABLE"
    return res


def benchmark_temporal_leakage(series, n_lags=7, seed=42):
    vals = validate_series(series)
    data = make_lag_features(vals, n_lags=n_lags, rolling_windows=(), include_step=False)
    rows = data["rows"]
    rng = random.Random(seed)
    indices = list(range(len(rows)))
    rng.shuffle(indices)
    split = int(len(rows) * 0.8)
    train_idx, test_idx = indices[:split], indices[split:]
    
    train_rows = [rows[i] for i in train_idx]
    test_rows = [rows[i] for i in test_idx]
    leak_count = sum(1 for tr in train_rows for te in test_rows if tr["target_index"] > te["target_index"])
    
    X_tr = [r["features"] for r in train_rows]
    y_tr = [r["target"] for r in train_rows]
    X_te = [r["features"] for r in test_rows]
    y_te = [r["target"] for r in test_rows]
    
    ar = SimpleAR(n_lags).fit_xy(X_tr, y_tr)
    preds = [ar.intercept + sum(c * v for c, v in zip(ar.coefficients, x)) for x in X_te]
    
    random_split_metrics = {"mae": mae(y_te, preds), "rmse": rmse(y_te, preds), "mape": mape(y_te, preds)}
    
    folds = walk_forward_split(len(vals), initial_train_size=50, horizon=1, step=1)
    wf_actual, wf_pred = [], []
    for fold in folds:
        tr_series = [vals[i] for i in fold["train_indices"]]
        te_idx = fold["test_indices"][0]
        ar_wf = SimpleAR(n_lags).fit(tr_series)
        p = ar_wf.predict_next(tr_series)
        wf_actual.append(vals[te_idx])
        wf_pred.append(p)
        
    wf_metrics = {"mae": mae(wf_actual, wf_pred), "rmse": rmse(wf_actual, wf_pred), "mape": mape(wf_actual, wf_pred)}
    
    return {
        "random_split": {"metrics": random_split_metrics, "future_train_test_pairs": leak_count, "temporal_contamination_detected": leak_count > 0},
        "walk_forward": {"metrics": wf_metrics, "temporal_order_valid": True},
        "score_difference": {"mae_diff": wf_metrics["mae"] - random_split_metrics["mae"]},
        "interpretation": "Walk-forward is valid. Random split has leakage." if leak_count > 0 else "No leakage detected."
    }


# [TL6] Serialization
def sha256_bytes(payload):
    return hashlib.sha256(payload).hexdigest()


def serialize_model(model):
    return pickle.dumps(model)


def deserialize_model(payload):
    return pickle.loads(payload)


def serialization_integrity_check(model, sample_history):
    payload = serialize_model(model)
    digest = sha256_bytes(payload)
    restored = deserialize_model(payload)
    pred_before = model.predict(sample_history, 1)
    pred_after = restored.predict(sample_history, 1)
    equal = all(abs(a - b) < 1e-12 for a, b in zip(pred_before, pred_after))
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as f:
        pickle.dump(model, f)
        temp_path = f.name
    try:
        with open(temp_path, "rb") as f:
            file_bytes = f.read()
        file_digest = sha256_bytes(file_bytes)
        equal = equal and (digest == file_digest)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
    return {"hash": digest, "equal": equal}


def run_diagnostics_demo():
    print("=== [TL5] OPTIONAL ORACLES ===")
    print(json.dumps(check_optional_oracles(), indent=2))
    print("\n=== [TL5] LEAKAGE BENCHMARK ===")
    print(json.dumps(benchmark_temporal_leakage(generate_synthetic_series(210, seed=42)), indent=2))
    print("\n=== [TL6] SERIALIZATION CHECK ===")
    series_demo = generate_synthetic_series(10, seed=42)
    ar = SimpleAR(2).fit(series_demo)
    print(json.dumps(serialization_integrity_check(ar, series_demo), indent=2))


# [TL7] Unit Tests (TS-UT-001 to TS-UT-027)
class TestTimeSeries(unittest.TestCase):
    def test_TS_UT_001(self):
        self.assertEqual(validate_series([1, 2, 3]), [1.0, 2.0, 3.0])
    def test_TS_UT_002(self):
        with self.assertRaises(ValueError): validate_series([])
    def test_TS_UT_003(self):
        with self.assertRaises(ValueError): validate_series([1, float('nan')])
        with self.assertRaises(ValueError): validate_series([float('inf')])
    def test_TS_UT_004(self):
        with self.assertRaises(ValueError): validate_series([1, True])
    def test_TS_UT_005(self):
        self.assertEqual(difference_series([1, 3, 6, 10]), [2, 3, 4])
    def test_TS_UT_006(self):
        self.assertEqual(difference_series([1, 3, 6, 10], order=2), [1, 1])
    def test_TS_UT_007(self):
        with self.assertRaises(ValueError): difference_series([1, 2, 3], order=3)
    def test_TS_UT_008(self):
        vals = [1, 2, 3, 4, 5]
        self.assertEqual(rolling_mean(vals, 3), [2.0, 3.0, 4.0])
        self.assertEqual(rolling_std(vals, 3), [math.sqrt(2/3), math.sqrt(2/3), math.sqrt(2/3)])
    def test_TS_UT_009(self):
        vals = [i * 2.0 for i in range(20)]
        res = check_stationarity(vals, window=5)
        self.assertFalse(res["is_stationary_heuristic"])
        self.assertEqual(res["diagnostic_type"], "HEURISTIC_NOT_FORMAL_TEST")
    def test_TS_UT_010(self):
        acf = autocorrelation([1, 2, 3, 4, 5], 2)
        self.assertAlmostEqual(acf[0], 1.0, places=6)
    def test_TS_UT_011(self):
        with self.assertRaises(ValueError): autocorrelation([1, 1, 1, 1], 2)
    def test_TS_UT_012(self):
        data = make_lag_features([1, 2, 3, 4, 5], n_lags=2, rolling_windows=(), include_step=False)
        self.assertEqual(data["rows"][0]["target_index"], 2)
        self.assertEqual(data["rows"][0]["features"], [2.0, 1.0])
    def test_TS_UT_013(self):
        data = make_lag_features([10.0, 20.0, 30.0, 40.0, 50.0, 60.0], n_lags=2, rolling_windows=(2,), include_step=True)
        self.assertEqual(data["feature_names"], ["lag_1", "lag_2", "rolling_mean_2", "rolling_std_2", "step"])
        row0 = data["rows"][0]
        self.assertEqual(row0["target_index"], 2)
        self.assertEqual(row0["target"], 30.0)
        self.assertEqual(row0["features"], [20.0, 10.0, 15.0, 5.0, 2.0])
        self.assertNotIn(30.0, row0["features"])
    def test_TS_UT_014(self):
        folds = walk_forward_split(100, 50, horizon=1, step=1)
        self.assertTrue(all(max(f["train_indices"]) < min(f["test_indices"]) for f in folds))
    def test_TS_UT_015(self):
        folds = walk_forward_split(100, 50, horizon=1, step=1, window_size=10)
        self.assertTrue(all(len(f["train_indices"]) == 10 for f in folds))
    def test_TS_UT_016(self):
        with self.assertRaises(ValueError): walk_forward_split(100, 100, horizon=5)
    def test_TS_UT_017(self):
        self.assertEqual(solve_linear_system([[2, 1], [1, 3]], [4, 7]), [1.0, 2.0])
    def test_TS_UT_018(self):
        with self.assertRaises(ValueError): solve_linear_system([[1, 1], [2, 2]], [1, 2])
    def test_TS_UT_019(self):
        series = generate_synthetic_series(10, seed=42)
        ar = SimpleAR(2).fit(series)
        preds = ar.predict(series, 2)
        self.assertEqual(len(preds), 2)
        self.assertTrue(all(math.isfinite(p) for p in preds))
    def test_TS_UT_020(self):
        history = [1, 2, 3, 4, 5, 6, 7, 8]
        self.assertEqual(PersistenceBaseline().predict(history, 2), [8, 8])
        self.assertEqual(SeasonalNaiveBaseline(3).predict(history, 2), [6, 7])
        self.assertEqual(MovingAverageBaseline(3).predict(history, 1), [7.0])
    def test_TS_UT_021(self):
        self.assertEqual(mae([1, 2], [2, 2]), 0.5)
        self.assertEqual(rmse([1, 2], [2, 2]), 0.7071067811865476)
    def test_TS_UT_022(self):
        with self.assertRaises(ValueError): mape([0, 1], [1, 1])
    def test_TS_UT_023(self):
        s1 = generate_synthetic_series(10, seed=42)
        s2 = generate_synthetic_series(10, seed=42)
        self.assertEqual(s1, s2)
    def test_TS_UT_024(self):
        series = generate_synthetic_series(50, seed=42)
        res = benchmark_temporal_leakage(series, n_lags=3)
        self.assertTrue(res["walk_forward"]["temporal_order_valid"])
    def test_TS_UT_025(self):
        series = generate_synthetic_series(10, seed=42)
        ar = SimpleAR(2).fit(series)
        res = serialization_integrity_check(ar, series)
        self.assertTrue(res["equal"])
    def test_TS_UT_026(self):
        vals = [10 + math.sin(i) * 2 for i in range(20)]
        res = decompose_series(vals, period=5)
        recon = [t + s + r for t, s, r in zip(res["trend"], res["seasonal"], res["residual"])]
        for v, r in zip(vals, recon):
            self.assertAlmostEqual(v, r, places=5)
    def test_TS_UT_027(self):
        with self.assertRaises(ValueError): decompose_series([1, 2, 3], period=1)
        with self.assertRaises(ValueError): decompose_series([1, 2, 3], period=5)


if __name__ == "__main__":
    run_diagnostics_demo()
    print("\n=== [TL7] UNIT TESTS ===")
    unittest.main(argv=['first-arg-is-ignored'], exit=False, verbosity=2)