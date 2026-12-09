import math
import numpy as np

def _validate_num(val, name, integer_only=False):
    if isinstance(val, bool):
        raise ValueError(f"{name} must not be a boolean")
    if integer_only:
        if not isinstance(val, (int, np.integer)):
            raise ValueError(f"{name} must be an integer")
        return int(val)
    if not isinstance(val, (int, float, np.number)):
        raise ValueError(f"{name} must be numeric")
    fval = float(val)
    if not math.isfinite(fval):
        raise ValueError(f"{name} must be finite")
    return fval

def true_function(x):
    return np.sin(1.5 * x) + 0.5 * x

def generate_data(n_samples=30, noise_std=0.5, x_range=(-3, 3), seed=None):
    n_samples = _validate_num(n_samples, "n_samples", integer_only=True)
    noise_std = _validate_num(noise_std, "noise_std")
    if n_samples < 2:
        raise ValueError("n_samples must be >= 2")
    if noise_std < 0.0:
        raise ValueError("noise_std must be >= 0")
    if len(x_range) != 2:
        raise ValueError("x_range must have length 2")
    lo = _validate_num(x_range[0], "x_range[0]")
    hi = _validate_num(x_range[1], "x_range[1]")
    if lo >= hi:
        raise ValueError("x_range[0] must be < x_range[1]")
    if seed is not None:
        seed = _validate_num(seed, "seed", integer_only=True)

    rng = np.random.RandomState(seed)
    x = rng.uniform(lo, hi, n_samples)
    y = true_function(x) + rng.normal(0.0, noise_std, n_samples)
    return x, y

def fit_polynomial(x_train, y_train, degree, lam=0.0):
    degree = _validate_num(degree, "degree", integer_only=True)
    lam = _validate_num(lam, "lam")
    if degree < 0:
        raise ValueError("degree must be >= 0")
    if lam < 0.0:
        raise ValueError("lam must be >= 0")

    x_arr = np.asarray(x_train, dtype=float)
    y_arr = np.asarray(y_train, dtype=float)
    if x_arr.ndim != 1 or y_arr.ndim != 1:
        raise ValueError("x_train and y_train must be 1D")
    if x_arr.size == 0 or x_arr.size != y_arr.size:
        raise ValueError("x_train and y_train must be non-empty with equal length")
    if not np.all(np.isfinite(x_arr)) or not np.all(np.isfinite(y_arr)):
        raise ValueError("x_train and y_train must contain finite values")

    x_mean = float(np.mean(x_arr))
    x_scale = float(np.std(x_arr))
    if x_scale == 0.0:
        raise ValueError("x_train must not be constant")

    x_norm = (x_arr - x_mean) / x_scale
    design = np.vander(x_norm, degree + 1, increasing=True)

    if lam == 0.0:
        weights, _, _, _ = np.linalg.lstsq(design, y_arr, rcond=None)
    else:
        penalty = lam * np.eye(degree + 1)
        penalty[0, 0] = 0.0
        weights = np.linalg.solve(design.T @ design + penalty, design.T @ y_arr)

    if not np.all(np.isfinite(weights)):
        raise ValueError("Fitted weights are non-finite")

    return {
        "w": weights,
        "x_mean": x_mean,
        "x_scale": x_scale,
        "degree": degree,
    }

def predict_polynomial(x, model):
    x_arr = np.asarray(x, dtype=float)
    if not np.all(np.isfinite(x_arr)):
        raise ValueError("x must contain finite values")
    x_norm = (x_arr - model["x_mean"]) / model["x_scale"]
    design = np.vander(x_norm, model["degree"] + 1, increasing=True)
    return design @ model["w"]

def bias_variance_decomposition(
    degrees,
    n_samples=30,
    noise_std=0.5,
    x_range=(-3, 3),
    n_bootstrap=200,
    n_test_points=100,
    lam=0.0,
    seed=42,
):
    n_samples = _validate_num(n_samples, "n_samples", integer_only=True)
    noise_std = _validate_num(noise_std, "noise_std")
    n_bootstrap = _validate_num(n_bootstrap, "n_bootstrap", integer_only=True)
    n_test_points = _validate_num(n_test_points, "n_test_points", integer_only=True)
    lam = _validate_num(lam, "lam")
    if seed is not None:
        seed = _validate_num(seed, "seed", integer_only=True)
    if n_samples < 2:
        raise ValueError("n_samples must be >= 2")
    if noise_std < 0.0:
        raise ValueError("noise_std must be >= 0")
    if n_bootstrap < 1:
        raise ValueError("n_bootstrap must be >= 1")
    if n_test_points < 1:
        raise ValueError("n_test_points must be >= 1")
    if lam < 0.0:
        raise ValueError("lam must be >= 0")
    if len(x_range) != 2 or _validate_num(x_range[0], "x_range[0]") >= _validate_num(x_range[1], "x_range[1]"):
        raise ValueError("invalid x_range")
    if not degrees:
        raise ValueError("degrees must not be empty")

    rng = np.random.RandomState(seed)
    x_test = np.linspace(float(x_range[0]), float(x_range[1]), n_test_points)
    y_true = true_function(x_test)
    noise_var = float(noise_std ** 2)

    results = []
    for deg in degrees:
        deg_int = _validate_num(deg, "degree", integer_only=True)
        if deg_int < 0:
            raise ValueError("degree must be >= 0")
        preds = np.zeros((n_bootstrap, n_test_points), dtype=float)
        for b in range(n_bootstrap):
            x_tr = rng.uniform(float(x_range[0]), float(x_range[1]), n_samples)
            y_tr = true_function(x_tr) + rng.normal(0.0, noise_std, n_samples)
            model = fit_polynomial(x_tr, y_tr, deg_int, lam=lam)
            preds[b, :] = predict_polynomial(x_test, model)

        mean_pred = np.mean(preds, axis=0)
        bias_sq = float(np.mean((mean_pred - y_true) ** 2))
        variance = float(np.mean(np.var(preds, axis=0, ddof=0)))
        total_error = float(np.mean(np.mean((preds - y_true) ** 2, axis=1)) + noise_var)

        results.append(
            {
                "degree": deg_int,
                "mean_pred": mean_pred,
                "bias_sq": bias_sq,
                "variance": variance,
                "noise": noise_var,
                "total_error": total_error,
            }
        )
    return results

def bagging_predict(x_train, y_train, x_test, degree, n_models=10, lam=0.0, seed=42):
    n_models = _validate_num(n_models, "n_models", integer_only=True)
    if n_models < 1:
        raise ValueError("n_models must be >= 1")
    if seed is not None:
        seed = _validate_num(seed, "seed", integer_only=True)

    x_arr = np.asarray(x_train, dtype=float)
    y_arr = np.asarray(y_train, dtype=float)
    if x_arr.ndim != 1 or y_arr.ndim != 1 or x_arr.size != y_arr.size or x_arr.size < 2:
        raise ValueError("x_train and y_train must be 1D with equal length >= 2")

    rng = np.random.RandomState(seed)
    n = x_arr.size
    member_preds = []
    for _ in range(n_models):
        idx = rng.choice(n, size=n, replace=True)
        if np.std(x_arr[idx]) == 0.0:
            idx = np.arange(n)
        model = fit_polynomial(x_arr[idx], y_arr[idx], degree, lam=lam)
        member_preds.append(predict_polynomial(x_test, model))

    stacked = np.asarray(member_preds, dtype=float)
    return np.mean(stacked, axis=0), stacked

def demo_learning_curves(
    sizes=None,
    degree=5,
    n_runs=50,
    noise_std=0.5,
    x_range=(-3, 3),
    n_test_points=100,
    seed=42,
):
    if sizes is None:
        sizes = [10, 15, 20, 30, 50, 75, 100, 150, 200, 300]
    if not sizes:
        raise ValueError("sizes must not be empty")
    degree = _validate_num(degree, "degree", integer_only=True)
    n_runs = _validate_num(n_runs, "n_runs", integer_only=True)
    noise_std = _validate_num(noise_std, "noise_std")
    n_test_points = _validate_num(n_test_points, "n_test_points", integer_only=True)
    if seed is not None:
        seed = _validate_num(seed, "seed", integer_only=True)

    rng = np.random.RandomState(seed)
    x_test = np.linspace(float(x_range[0]), float(x_range[1]), n_test_points)
    y_test_noisy_ref = true_function(x_test)

    records = []
    for sz in sizes:
        n_sz = _validate_num(sz, "size", integer_only=True)
        if n_sz < 2:
            raise ValueError("each size must be >= 2")
        train_errs = []
        test_errs = []
        for _ in range(n_runs):
            x_tr = rng.uniform(float(x_range[0]), float(x_range[1]), n_sz)
            y_tr = true_function(x_tr) + rng.normal(0.0, noise_std, n_sz)
            model = fit_polynomial(x_tr, y_tr, degree, lam=0.0)
            tr_pred = predict_polynomial(x_tr, model)
            te_pred = predict_polynomial(x_test, model)
            train_errs.append(float(np.mean((tr_pred - y_tr) ** 2)))
            test_errs.append(float(np.mean((te_pred - y_test_noisy_ref) ** 2) + noise_std ** 2))
        avg_tr = float(np.mean(train_errs))
        avg_te = float(np.mean(test_errs))
        records.append(
            {
                "n_samples": n_sz,
                "train_error": avg_tr,
                "test_error": avg_te,
                "gap": avg_te - avg_tr,
            }
        )
    return records

def demo_regularization_sweep(
    alphas=None,
    degree=15,
    n_samples=30,
    n_bootstrap=200,
    noise_std=0.5,
    x_range=(-3, 3),
    seed=42,
):
    if alphas is None:
        alphas = [0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0, 10.0, 50.0, 100.0]
    if not alphas:
        raise ValueError("alphas must not be empty")
    results = []
    for alpha in alphas:
        lam_val = _validate_num(alpha, "alpha")
        res = bias_variance_decomposition(
            [degree],
            n_samples=n_samples,
            noise_std=noise_std,
            x_range=x_range,
            n_bootstrap=n_bootstrap,
            lam=lam_val,
            seed=seed,
        )[0]
        results.append({"alpha": lam_val, **res})
    return results