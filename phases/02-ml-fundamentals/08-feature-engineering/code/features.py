import math
import random
import itertools

def _is_valid_number(v):
    return not isinstance(v, bool) and isinstance(v, (int, float)) and math.isfinite(v)

def _validate_numeric_list(values, name="values"):
    if not values: raise ValueError(f"{name} is empty")
    for v in values:
        if not _is_valid_number(v): raise ValueError(f"{name} contains invalid values")

def _validate_matrix(features, name="features"):
    if not features: raise ValueError(f"{name} is empty")
    cols = len(features[0])
    if cols == 0: raise ValueError(f"{name} has 0 columns")
    for row in features:
        if len(row) != cols: raise ValueError(f"{name} is ragged")
        _validate_numeric_list(row, f"{name} row")

def min_max_scale(values):
    _validate_numeric_list(values)
    min_v, max_v = min(values), max(values)
    if max_v == min_v: return [0.0] * len(values)
    return [(v - min_v) / (max_v - min_v) for v in values]

def standardize(values):
    _validate_numeric_list(values)
    n = len(values)
    mean = sum(values) / n
    var = sum((x - mean)**2 for x in values) / n
    std = math.sqrt(var)
    if std == 0: return [0.0] * n
    return [(x - mean) / std for x in values]

def log_transform(values):
    _validate_numeric_list(values)
    res = []
    for v in values:
        if v <= -1.0: raise ValueError("value <= -1")
        res.append(math.log(v + 1.0))
    return res

def bin_values(values, n_bins=5):
    _validate_numeric_list(values)
    if not isinstance(n_bins, int) or isinstance(n_bins, bool) or n_bins < 1: raise ValueError("invalid n_bins")
    min_v, max_v = min(values), max(values)
    width = (max_v - min_v) / n_bins
    if width == 0: return [0] * len(values)
    return [min(int((v - min_v) / width), n_bins - 1) for v in values]

def polynomial_features(row, degree=2):
    _validate_numeric_list(row)
    if not isinstance(degree, int) or isinstance(degree, bool) or degree < 1: raise ValueError("invalid degree")
    res = []
    for d in range(1, degree + 1):
        for combo in itertools.combinations_with_replacement(range(len(row)), d):
            p = 1.0
            for idx in combo: p *= row[idx]
            res.append(p)
    return res

def robust_scale(values):
    _validate_numeric_list(values)
    s = sorted(values)
    n = len(s)
    def Q(p):
        h = (n - 1) * p
        floor_h = int(math.floor(h))
        return s[floor_h] + (h - floor_h) * (s[min(floor_h + 1, n - 1)] - s[floor_h])
    median = Q(0.5)
    iqr = Q(0.75) - Q(0.25)
    if iqr == 0: return [0.0] * n
    return [(v - median) / iqr for v in values]

def one_hot_encode(values):
    if not values: raise ValueError("empty")
    cats = sorted(set(values), key=lambda x: (str(type(x)), x))
    mat = [[1 if v == c else 0 for c in cats] for v in values]
    return mat, cats

def label_encode(values):
    if not values: raise ValueError("empty")
    mapping = {}
    res = []
    for v in values:
        if v not in mapping: mapping[v] = len(mapping)
        res.append(mapping[v])
    return res, mapping

def fit_target_encode(feature_values, target_values, smoothing=10.0):
    if not feature_values or len(feature_values) != len(target_values): raise ValueError("invalid length")
    _validate_numeric_list(target_values)
    if not _is_valid_number(smoothing) or smoothing < 0: raise ValueError("invalid smoothing")
    global_mean = sum(target_values) / len(target_values)
    cats = {}
    for f, t in zip(feature_values, target_values):
        if f not in cats: cats[f] = []
        cats[f].append(t)
    encoding_map = {}
    for f, ts in cats.items():
        cat_mean = sum(ts) / len(ts)
        count = len(ts)
        w = count / (count + smoothing)
        encoding_map[f] = w * cat_mean + (1.0 - w) * global_mean
    return encoding_map, global_mean

def transform_target_encode(feature_values, encoding_map, fallback_mean):
    if not _is_valid_number(fallback_mean): raise ValueError("invalid fallback")
    return [encoding_map.get(v, float(fallback_mean)) for v in feature_values]

def target_encode(feature_values, target_values, smoothing=10.0):
    emap, gmean = fit_target_encode(feature_values, target_values, smoothing)
    return transform_target_encode(feature_values, emap, gmean), emap

def leave_one_out_target_encode(feature_values, target_values, smoothing=10.0):
    if len(feature_values) != len(target_values) or len(feature_values) < 2: raise ValueError("invalid length")
    _validate_numeric_list(target_values)
    if not _is_valid_number(smoothing) or smoothing < 0: raise ValueError("invalid smoothing")
    
    n = len(feature_values)
    total_sum = sum(target_values)
    
    cats = {}
    for i, f in enumerate(feature_values):
        if f not in cats: cats[f] = []
        cats[f].append(i)
        
    res = []
    for i in range(n):
        f = feature_values[i]
        loo_global_mean = (total_sum - target_values[i]) / (n - 1)
        cat_indices = cats[f]
        if len(cat_indices) <= 1:
            res.append(loo_global_mean)
        else:
            cat_sum = sum(target_values[idx] for idx in cat_indices)
            cat_mean_loo = (cat_sum - target_values[i]) / (len(cat_indices) - 1)
            w = (len(cat_indices) - 1) / (len(cat_indices) - 1 + smoothing)
            res.append(w * cat_mean_loo + (1.0 - w) * loo_global_mean)
    return res

def count_vectorize(documents):
    if not isinstance(documents, (list, tuple)): raise ValueError("invalid type")
    if not documents: return [], {}
    for d in documents:
        if not isinstance(d, str): raise ValueError("not str")
    vocab = {}
    for d in documents:
        for w in d.lower().split():
            if w not in vocab: vocab[w] = len(vocab)
    mat = []
    for d in documents:
        vec = [0] * len(vocab)
        for w in d.lower().split():
            vec[vocab[w]] += 1
        mat.append(vec)
    return mat, vocab

def tfidf(documents):
    if not isinstance(documents, (list, tuple)): raise ValueError("invalid type")
    if not documents: return [], {}
    for d in documents:
        if not isinstance(d, str): raise ValueError("not str")
    
    mat, vocab = count_vectorize(documents)
    n_docs = len(documents)
    
    doc_freq = {w: 0 for w in vocab}
    for d in documents:
        unique_words = set(d.lower().split())
        for w in unique_words:
            doc_freq[w] += 1
            
    tfidf_mat = []
    for i, d in enumerate(documents):
        words = d.lower().split()
        n_words = len(words)
        vec = [0.0] * len(vocab)
        if n_words > 0:
            for w, idx in vocab.items():
                tf = mat[i][idx] / n_words
                idf = math.log(n_docs / doc_freq[w])
                vec[idx] = tf * idf
        tfidf_mat.append(vec)
    return tfidf_mat, vocab

def impute_mean(values):
    if not values: raise ValueError("empty")
    non_none = [v for v in values if v is not None]
    if not non_none: return [0.0] * len(values), 0.0
    for v in non_none:
        if not _is_valid_number(v): raise ValueError("invalid")
    mean = sum(non_none) / len(non_none)
    return [mean if v is None else v for v in values], mean

def impute_median(values):
    if not values: raise ValueError("empty")
    non_none = [v for v in values if v is not None]
    if not non_none: return [0.0] * len(values), 0.0
    for v in non_none:
        if not _is_valid_number(v): raise ValueError("invalid")
    s = sorted(non_none)
    n = len(s)
    if n % 2 == 1: med = s[n // 2]
    else: med = (s[n//2 - 1] + s[n//2]) / 2.0
    return [med if v is None else v for v in values], med

def impute_mode(values):
    non_none = [v for v in values if v is not None]
    if not non_none: return list(values), None
    counts = {}
    for v in non_none:
        if v not in counts: counts[v] = 0
        counts[v] += 1
    max_count = max(counts.values())
    for v in non_none:
        if counts[v] == max_count:
            mode = v
            break
    return [mode if v is None else v for v in values], mode

def add_missing_indicator(values):
    return [1 if v is None else 0 for v in values]

def correlation(x, y):
    _validate_numeric_list(x)
    _validate_numeric_list(y)
    if len(x) != len(y): raise ValueError("length mismatch")
    n = len(x)
    mean_x = sum(x) / n
    mean_y = sum(y) / n
    var_x = sum((v - mean_x)**2 for v in x) / n
    var_y = sum((v - mean_y)**2 for v in y) / n
    std_x = math.sqrt(var_x)
    std_y = math.sqrt(var_y)
    if std_x == 0 or std_y == 0: return 0.0
    cov = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n)) / n
    corr = cov / (std_x * std_y)
    return max(-1.0, min(1.0, corr))

def mutual_information(feature, target, n_bins=10):
    _validate_numeric_list(feature)
    if len(feature) != len(target): raise ValueError("length mismatch")
    if not isinstance(n_bins, int) or isinstance(n_bins, bool) or n_bins < 1: raise ValueError("invalid n_bins")
    
    for t in target:
        if isinstance(t, float): raise ValueError("target float not allowed")
        if t is None: raise ValueError("target None not allowed")
    
    min_v, max_v = min(feature), max(feature)
    width = (max_v - min_v) / n_bins
    if width == 0:
        bins = [0] * len(feature)
    else:
        bins = [min(int((v - min_v) / width), n_bins - 1) for v in feature]
        
    n = len(feature)
    joint_counts = {}
    for b, t in zip(bins, target):
        joint_counts[(b, t)] = joint_counts.get((b, t), 0) + 1
        
    bin_counts = {}
    target_counts = {}
    for b, t in zip(bins, target):
        bin_counts[b] = bin_counts.get(b, 0) + 1
        target_counts[t] = target_counts.get(t, 0) + 1
        
    mi = 0.0
    for (b, t), count in joint_counts.items():
        p_joint = count / n
        p_bin = bin_counts[b] / n
        p_target = target_counts[t] / n
        mi += p_joint * math.log(p_joint / (p_bin * p_target))
        
    return max(0.0, mi)

def variance_threshold(features, threshold=0.01):
    _validate_matrix(features)
    if not _is_valid_number(threshold) or threshold < 0: raise ValueError("invalid threshold")
    n = len(features)
    cols = len(features[0])
    kept = []
    for c in range(cols):
        col_data = [row[c] for row in features]
        mean = sum(col_data) / n
        var = sum((v - mean)**2 for v in col_data) / n
        if var >= threshold:
            kept.append(c)
    return kept

def remove_correlated(features, threshold=0.9):
    _validate_matrix(features)
    if not _is_valid_number(threshold) or threshold < 0 or threshold > 1: raise ValueError("invalid threshold")
    cols = len(features[0])
    to_remove = set()
    for i in range(cols):
        if i in to_remove: continue
        for j in range(i + 1, cols):
            if j in to_remove: continue
            x = [row[i] for row in features]
            y = [row[j] for row in features]
            if abs(correlation(x, y)) >= threshold:
                to_remove.add(j)
    return [i for i in range(cols) if i not in to_remove]

def select_features(features, target, var_threshold=0.01, corr_threshold=0.9, top_k=None, n_bins=10):
    _validate_matrix(features)
    if top_k is not None:
        if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k < 1: raise ValueError("invalid top_k")
        
    var_kept = variance_threshold(features, var_threshold)
    sub_features = [[row[c] for c in var_kept] for row in features]
    corr_kept_sub = remove_correlated(sub_features, corr_threshold)
    corr_kept = [var_kept[i] for i in corr_kept_sub]
    
    mi_scores = {}
    for c in corr_kept:
        col_data = [row[c] for row in features]
        mi_scores[c] = mutual_information(col_data, target, n_bins)
        
    sorted_cols = sorted(mi_scores.keys(), key=lambda c: (-mi_scores[c], c))
    
    if top_k is not None:
        selected_indices = sorted_cols[:top_k]
    else:
        selected_indices = sorted_cols
        
    selected_features = [[row[c] for c in selected_indices] for row in features]
    
    return {
        "selected_indices": selected_indices,
        "variance_kept": var_kept,
        "correlation_kept": corr_kept,
        "mi_scores": mi_scores,
        "selected_features": selected_features
    }

def make_housing_data(n=200, seed=42):
    if not isinstance(n, int) or isinstance(n, bool) or n < 1: raise ValueError("invalid n")
    rng = random.Random(seed)
    data = []
    for _ in range(n):
        luas_m2 = round(rng.uniform(50.0, 350.0), 1)
        kamar = rng.randint(1, 6)
        usia_bangunan = rng.randint(0, 50)
        if rng.random() < 0.05: usia_bangunan = None
        
        jarak_stasiun_km = round(rng.uniform(0.5, 25.0), 1)
        if rng.random() < 0.05: jarak_stasiun_km = None
        
        u_val = usia_bangunan if usia_bangunan is not None else 25.0
        j_val = jarak_stasiun_km if jarak_stasiun_km is not None else 10.0
        
        harga_juta = round(500.0 + 12.0*luas_m2 + 150.0*kamar - 8.0*u_val - 15.0*j_val + rng.gauss(0.0, 50.0), 1)
        
        data.append({
            "luas_m2": luas_m2,
            "kamar": kamar,
            "usia_bangunan": usia_bangunan,
            "jarak_stasiun_km": jarak_stasiun_km,
            "harga_juta": harga_juta
        })
    return data