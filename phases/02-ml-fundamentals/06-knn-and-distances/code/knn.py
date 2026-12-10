import math
import time
import random
from collections import Counter

def _validate_vector(v, name="vector"):
    if not v: raise ValueError(f"{name} is empty")
    for val in v:
        if isinstance(val, bool) or not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val):
            raise ValueError(f"{name} contains non-finite or invalid values")
    if not math.isfinite(sum(v)):
        raise ValueError(f"{name} sum is not finite")

def l1_distance(a, b):
    _validate_vector(a, "vector a")
    _validate_vector(b, "vector b")
    if len(a) != len(b): raise ValueError("Vector lengths mismatch")
    return sum(abs(x - y) for x, y in zip(a, b))

def l2_distance(a, b):
    _validate_vector(a, "vector a")
    _validate_vector(b, "vector b")
    if len(a) != len(b): raise ValueError("Vector lengths mismatch")
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def cosine_distance(a, b):
    _validate_vector(a, "vector a")
    _validate_vector(b, "vector b")
    if len(a) != len(b): raise ValueError("Vector lengths mismatch")
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x ** 2 for x in a))
    norm_b = math.sqrt(sum(y ** 2 for y in b))
    if norm_a == 0 or norm_b == 0:
        return 1.0
    return 1.0 - dot / (norm_a * norm_b)

def minkowski_distance(a, b, p=2):
    _validate_vector(a, "vector a")
    _validate_vector(b, "vector b")
    if len(a) != len(b): raise ValueError("Vector lengths mismatch")
    if p <= 0 or math.isnan(p):
        raise ValueError("p must be > 0 and not NaN")
    if p == float('inf'):
        return max(abs(x - y) for x, y in zip(a, b))
    return sum(abs(x - y) ** p for x, y in zip(a, b)) ** (1.0 / p)

def _validate_matrix(X):
    if not X: raise ValueError("Matrix is empty")
    n_features = len(X[0])
    if n_features == 0: raise ValueError("Features dimension is zero")
    for row in X:
        if len(row) != n_features: raise ValueError("Inconsistent dimensions")
        _validate_vector(row, "row")

def standardize(X, means=None, stds=None):
    _validate_matrix(X)
    if (means is None) != (stds is None):
        raise ValueError("means and stds must be provided together")
    
    n_features = len(X[0])
    if means is None:
        means = [sum(col) / len(col) for col in zip(*X)]
        stds = [math.sqrt(sum((x - m) ** 2 for x in col) / len(col)) for col, m in zip(zip(*X), means)]
        stds = [max(1e-10, s) for s in stds]
    else:
        if len(means) != n_features or len(stds) != n_features:
            raise ValueError("means/stds dimension mismatch")
        _validate_vector(means)
        _validate_vector(stds)
        if any(s <= 0 for s in stds): raise ValueError("stds must be > 0")

    X_scaled = [[(x - m) / s for x, m, s in zip(row, means, stds)] for row in X]
    return X_scaled, means, stds

class KNN:
    def __init__(self, k=5, distance_fn=l2_distance, weighted=False, task='classification', eps=1e-10):
        if isinstance(k, bool) or not isinstance(k, int) or k <= 0: raise ValueError("k must be a positive integer")
        if not callable(distance_fn): raise ValueError("distance_fn must be callable")
        if not isinstance(weighted, bool): raise ValueError("weighted must be bool")
        if task not in ('classification', 'regression'): raise ValueError("task must be classification or regression")
        if isinstance(eps, bool) or not isinstance(eps, (int, float)) or eps <= 0 or math.isnan(eps) or math.isinf(eps):
            raise ValueError("eps must be positive and finite")
        
        self.k = k
        self.distance_fn = distance_fn
        self.weighted = weighted
        self.task = task
        self.eps = eps
        self.X_train = None
        self.y_train = None

    def fit(self, X, y):
        _validate_matrix(X)
        if len(X) != len(y): raise ValueError("X and y lengths mismatch")
        if self.task == 'regression':
            for v in y:
                if isinstance(v, bool) or not isinstance(v, (int, float)) or math.isnan(v) or math.isinf(v):
                    raise ValueError("Regression targets must be finite numbers")
        self.X_train = X
        self.y_train = y
        return self

    def predict(self, X):
        if self.X_train is None: raise ValueError("Model not fitted")
        if not X: raise ValueError("Empty input for prediction")
        if self.k > len(self.X_train): raise ValueError("k cannot be greater than number of training samples")

        is_1d = isinstance(X[0], (int, float))
        X_test = [X] if is_1d else X
        _validate_matrix(X_test)

        if len(X_test[0]) != len(self.X_train[0]): raise ValueError("Feature dimension mismatch")

        results = []
        for x in X_test:
            dists = [(self.distance_fn(x, x_tr), i) for i, x_tr in enumerate(self.X_train)]
            dists.sort(key=lambda item: (item[0], item[1]))
            neighbors = dists[:self.k]

            zero_dist_neighbors = [n for n in neighbors if n[0] == 0.0]
            if zero_dist_neighbors:
                neighbors = zero_dist_neighbors

            if self.task == 'regression':
                if self.weighted:
                    weights = [1.0 / (d + self.eps) for d, _ in neighbors]
                    total_w = sum(weights)
                    pred = sum(self.y_train[i] * w for (d, i), w in zip(neighbors, weights)) / total_w
                else:
                    pred = sum(self.y_train[i] for _, i in neighbors) / len(neighbors)
                results.append(pred)
            else:
                votes = Counter(self.y_train[i] for _, i in neighbors)
                best_vote_count = max(votes.values())
                tied_classes = [c for c, count in votes.items() if count == best_vote_count]
                
                if len(tied_classes) > 1:
                    best_class = None
                    best_weight = -1
                    best_dist = float('inf')
                    best_idx = float('inf')

                    for cls in tied_classes:
                        cls_neighbors = [(d, i) for d, i in neighbors if self.y_train[i] == cls]
                        if self.weighted:
                            w_sum = sum(1.0 / (d + self.eps) for d, _ in cls_neighbors)
                        else:
                            w_sum = len(cls_neighbors)
                        min_d = min(d for d, _ in cls_neighbors)
                        min_idx = min(i for _, i in cls_neighbors)

                        if w_sum > best_weight or \
                           (w_sum == best_weight and min_d < best_dist) or \
                           (w_sum == best_weight and min_d == best_dist and min_idx < best_idx):
                            best_weight = w_sum
                            best_dist = min_d
                            best_idx = min_idx
                            best_class = cls
                    results.append(best_class)
                else:
                    results.append(tied_classes[0])

        return results[0] if is_1d else results

class KDNode:
    def __init__(self, point, index, axis, left=None, right=None):
        self.point = point
        self.index = index
        self.axis = axis
        self.left = left
        self.right = right

class KDTree:
    def __init__(self, X, indices=None, depth=0):
        _validate_matrix(X)
        if indices is None:
            indices = list(range(len(X)))
        if not indices:
            self.node = None
            return

        axis = depth % len(X[0])
        sorted_indices = sorted(indices, key=lambda i: (X[i][axis], i))
        median_idx = len(sorted_indices) // 2
        median_orig_idx = sorted_indices[median_idx]

        self.node = KDNode(
            point=X[median_orig_idx],
            index=median_orig_idx,
            axis=axis,
            left=KDTree(X, sorted_indices[:median_idx], depth + 1).node,
            right=KDTree(X, sorted_indices[median_idx+1:], depth + 1).node
        )

    def query(self, point, k=1):
        _validate_vector(point)
        if self.node is None or len(point) != len(self.node.point):
            raise ValueError("Point dimension mismatch or empty tree")
        
        best_neighbors = []
        
        def _search(node):
            if node is None: return

            dist = l2_distance(point, node.point)
            if len(best_neighbors) < k:
                best_neighbors.append((dist, node.index))
                best_neighbors.sort(key=lambda x: (x[0], x[1]))
            elif dist < best_neighbors[-1][0] or (dist == best_neighbors[-1][0] and node.index < best_neighbors[-1][1]):
                best_neighbors.pop()
                best_neighbors.append((dist, node.index))
                best_neighbors.sort(key=lambda x: (x[0], x[1]))

            axis = node.axis
            diff = point[axis] - node.point[axis]
            
            near_child = node.left if diff < 0 else node.right
            far_child = node.right if diff < 0 else node.left

            _search(near_child)

            worst_dist = best_neighbors[-1][0] if len(best_neighbors) == k else float('inf')
            if abs(diff) <= worst_dist:
                _search(far_child)

        _search(self.node)
        return best_neighbors

def curse_of_dimensionality_ratio(dims=(2, 5, 10, 50, 100), n_points=120, seed=42):
    rng = random.Random(seed)
    results = {}
    for d in dims:
        if d <= 0: raise ValueError("dims must be > 0")
        pts = [[rng.random() for _ in range(d)] for _ in range(n_points)]
        origin = [0.0] * d
        dists = [l2_distance(origin, p) for p in pts]
        mean_dist = sum(dists) / len(dists)
        max_dist = max(dists)
        min_dist = min(dists)
        ratio = (max_dist - min_dist) / (mean_dist + 1e-10)
        results[d] = ratio
    return results

def benchmark_kdtree_vs_bruteforce(n_points=300, dims=2, n_queries=20, k=3, seed=42):
    if n_points <= 0 or dims <= 0 or n_queries <= 0 or k <= 0:
        raise ValueError("Parameters must be positive")
    rng = random.Random(seed)
    X = [[rng.random() for _ in range(dims)] for _ in range(n_points)]
    queries = [[rng.random() for _ in range(dims)] for _ in range(n_queries)]
    
    tree = KDTree(X)
    
    t0 = time.perf_counter()
    for q in queries:
        tree.query(q, k)
    t_kd = time.perf_counter() - t0
    
    t0 = time.perf_counter()
    for q in queries:
        dists = sorted((l2_distance(q, p), i) for i, p in enumerate(X))
        dists[:k]
    t_brute = time.perf_counter() - t0
    
    return {"kdtree_time": t_kd, "brute_time": t_brute, "speedup": t_brute / (t_kd + 1e-10)}