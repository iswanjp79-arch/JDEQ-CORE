import math
from collections import Counter

class SplitMix64:
    def __init__(self, seed):
        self.state = seed & 0xFFFFFFFFFFFFFFFF
    def next_u64(self):
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)
    def random(self):
        return self.next_u64() / 2**64
    def randrange(self, n):
        return int(self.random() * n)

def confusion_matrix_values(y_true, y_pred):
    if len(y_true) != len(y_pred): raise ValueError("Dimension mismatch")
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1)
    tn = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 0)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0)
    return tp, tn, fp, fn

def precision(y_true, y_pred):
    tp, tn, fp, fn = confusion_matrix_values(y_true, y_pred)
    return tp / (tp + fp) if (tp + fp) > 0 else 0.0

def recall(y_true, y_pred):
    tp, tn, fp, fn = confusion_matrix_values(y_true, y_pred)
    return tp / (tp + fn) if (tp + fn) > 0 else 0.0

def f1_score(y_true, y_pred):
    p = precision(y_true, y_pred)
    r = recall(y_true, y_pred)
    return 2 * p * r / (p + r) if (p + r) > 0 else 0.0

def fbeta_score(y_true, y_pred, beta=2.0):
    p = precision(y_true, y_pred)
    r = recall(y_true, y_pred)
    b2 = beta * beta
    return (1 + b2) * p * r / (b2 * p + r) if (b2 * p + r) > 0 else 0.0

def mcc(y_true, y_pred):
    tp, tn, fp, fn = confusion_matrix_values(y_true, y_pred)
    num = (tp * tn) - (fp * fn)
    den = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    return num / den if den > 0 else 0.0

def auprc(y_true, y_probs):
    if len(set(y_true)) < 2: raise ValueError("Only 1 class present")
    pairs = sorted(zip(y_probs, y_true), key=lambda x: x[0], reverse=True)
    tp, fp = 0, 0
    precisions, recalls = [], []
    total_pos = sum(y_true)
    
    prev_score = None
    for score, label in pairs:
        if score != prev_score:
            precisions.append(tp / (tp + fp) if (tp + fp) > 0 else 1.0)
            recalls.append(tp / total_pos)
            prev_score = score
        if label == 1: tp += 1
        else: fp += 1
    precisions.append(tp / (tp + fp) if (tp + fp) > 0 else 1.0)
    recalls.append(tp / total_pos)
    
    area = 0.0
    for i in range(1, len(recalls)):
        area += (recalls[i] - recalls[i-1]) * (precisions[i] + precisions[i-1]) / 2.0
    return area

def make_imbalanced_data(n_majority, n_minority, seed=42):
    rng = SplitMix64(seed)
    X = [[rng.random(), rng.random()] for _ in range(n_majority)]
    y = [0] * n_majority
    X += [[rng.random() + 0.5, rng.random() + 0.5] for _ in range(n_minority)]
    y += [1] * n_minority
    return X, y

def random_oversample(X, y, target_ratio=1.0, seed=42):
    rng = SplitMix64(seed)
    c = Counter(y)
    maj, mino = max(c.values()), min(c.values())
    target_mino = int(maj * target_ratio)
    n_synth = max(0, target_mino - mino)
    
    mino_indices = [i for i, v in enumerate(y) if v == 1]
    if not mino_indices: return X, y
    
    new_X = list(X)
    new_y = list(y)
    for _ in range(n_synth):
        idx = mino_indices[rng.randrange(len(mino_indices))]
        new_X.append(list(X[idx]))
        new_y.append(1)
    return new_X, new_y

def random_undersample(X, y, target_ratio=1.0, seed=42):
    rng = SplitMix64(seed)
    c = Counter(y)
    maj, mino = max(c.values()), min(c.values())
    target_maj = int(mino / target_ratio)
    
    maj_indices = [i for i, v in enumerate(y) if v == 0]
    mino_indices = [i for i, v in enumerate(y) if v == 1]
    
    rng_ = SplitMix64(seed)
    for i in range(len(maj_indices)-1, 0, -1):
        j = rng_.randrange(i + 1)
        maj_indices[i], maj_indices[j] = maj_indices[j], maj_indices[i]
        
    chosen_maj = maj_indices[:target_maj]
    chosen = chosen_maj + mino_indices
    return [X[i] for i in chosen], [y[i] for i in chosen]

def smote(X_minority, k=5, n_synthetic=100, seed=42):
    if len(X_minority) < k + 1: raise ValueError("Not enough samples for k-NN")
    rng = SplitMix64(seed)
    n_features = len(X_minority[0])
    synth = []
    for _ in range(n_synthetic):
        idx1 = rng.randrange(len(X_minority))
        dists = []
        for i, x2 in enumerate(X_minority):
            if i == idx1: continue
            d = math.sqrt(sum((a-b)**2 for a,b in zip(X_minority[idx1], x2)))
            dists.append((d, i))
        dists.sort(key=lambda x: (x[0], x[1]))
        nbrs = dists[:k]
        idx2 = nbrs[rng.randrange(k)][1]
        t = rng.random()
        new_x = [x1 + t * (x2 - x1) for x1, x2 in zip(X_minority[idx1], X_minority[idx2])]
        synth.append(new_x)
    return synth

def stratified_split_indices(y, train_ratio=0.70, validation_ratio=0.15, test_ratio=0.15, seed=42):
    rng = SplitMix64(seed)
    pos = [i for i, v in enumerate(y) if v == 1]
    neg = [i for i, v in enumerate(y) if v == 0]
    
    def shuffle(lst):
        for i in range(len(lst)-1, 0, -1):
            j = rng.randrange(i + 1)
            lst[i], lst[j] = lst[j], lst[i]
            
    shuffle(pos); shuffle(neg)
    
    def split_list(lst):
        n = len(lst)
        tr = int(n * train_ratio)
        va = int(n * validation_ratio)
        return lst[:tr], lst[tr:tr+va], lst[tr+va:]
        
    p_tr, p_va, p_te = split_list(pos)
    n_tr, n_va, n_te = split_list(neg)
    
    return p_tr + n_tr, p_va + n_va, p_te + n_te

def compute_class_weights(y):
    c = Counter(y)
    n = len(y)
    k = len(c)
    return {cls: n / (k * count) for cls, count in c.items()}

def logistic_regression_weighted(X, y, weights, lr=0.01, epochs=1000, l2=0.0):
    if not X: return {"weights": [], "bias": 0.0}
    n_features = len(X[0])
    w = [0.0] * n_features
    b = 0.0
    
    for _ in range(epochs):
        dw = [0.0] * n_features
        db = 0.0
        for i in range(len(X)):
            if len(X[i]) != n_features: raise ValueError("Feature dimension mismatch")
            z = sum(w[j]*X[i][j] for j in range(n_features)) + b
            z = max(-500, min(500, z))
            pred = 1.0 / (1.0 + math.exp(-z))
            err = pred - y[i]
            w_i = weights.get(y[i], 1.0)
            for j in range(n_features):
                dw[j] += err * X[i][j] * w_i
            db += err * w_i
            
        for j in range(n_features):
            w[j] -= lr * (dw[j]/len(X) + l2 * w[j])
        b -= lr * (db/len(X))
        
    return {"weights": w, "bias": b}

def predict_proba(X, model):
    w = model["weights"]
    b = model["bias"]
    probs = []
    for x in X:
        if len(x) != len(w): raise ValueError("Feature dimension mismatch")
        z = sum(wj * xj for wj, xj in zip(w, x)) + b
        z = max(-500, min(500, z))
        probs.append(1.0 / (1.0 + math.exp(-z)))
    return probs

def predict_label(y_probs, threshold=0.5):
    return [1 if p >= threshold else 0 for p in y_probs]

def bayes_cost_threshold(c_fp, c_fn):
    return c_fp / (c_fp + c_fn) if (c_fp + c_fn) > 0 else 0.5

def cost_sensitive_predict(y_probs, c_fp, c_fn):
    thresh = bayes_cost_threshold(c_fp, c_fn)
    return predict_label(y_probs, thresh)

def find_optimal_threshold(y_true, y_probs, metric="f1", beta=2.0, c_fp=1.0, c_fn=20.0):
    best_thresh = 1.0
    best_score = -1.0
    
    thresholds = sorted(list(set(y_probs)), reverse=True)
    for th in thresholds:
        y_pred = predict_label(y_probs, th)
        if metric == "f1": score = f1_score(y_true, y_pred)
        elif metric == "fbeta": score = fbeta_score(y_true, y_pred, beta)
        elif metric == "cost":
            tp, tn, fp, fn = confusion_matrix_values(y_true, y_pred)
            score = -(fp * c_fp + fn * c_fn)
        else: score = 0.0
        
        if score > best_score:
            best_score = score
            best_thresh = th
    return best_thresh

def check_optional_oracles():
    import importlib.util
    return {
        "numpy": importlib.util.find_spec("numpy") is not None,
        "sklearn": importlib.util.find_spec("sklearn") is not None,
        "imblearn": importlib.util.find_spec("imblearn") is not None
    }