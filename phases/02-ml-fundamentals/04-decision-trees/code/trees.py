import math
import random
from collections import Counter

def gini_impurity(labels):
    if not labels: return 0.0
    counts = Counter(labels)
    total = len(labels)
    return 1.0 - sum((c / total) ** 2 for c in counts.values())

def entropy(labels):
    if not labels: return 0.0
    counts = Counter(labels)
    total = len(labels)
    return -sum((c / total) * math.log2(c / total) for c in counts.values() if c > 0)

def information_gain(parent_labels, left_labels, right_labels, criterion='gini'):
    if not parent_labels: return 0.0
    metric = gini_impurity if criterion == 'gini' else entropy
    parent_imp = metric(parent_labels)
    n = len(parent_labels)
    n_l, n_r = len(left_labels), len(right_labels)
    if n_l == 0 or n_r == 0:
        return 0.0
    child_imp = (n_l / n) * metric(left_labels) + (n_r / n) * metric(right_labels)
    return parent_imp - child_imp

def variance_reduction(parent_y, left_y, right_y):
    if not parent_y: return 0.0
    def variance(y):
        if not y: return 0.0
        mean = sum(y) / len(y)
        return sum((v - mean)**2 for v in y) / len(y)
    n = len(parent_y)
    n_l, n_r = len(left_y), len(right_y)
    if n_l == 0 or n_r == 0:
        return 0.0
    return variance(parent_y) - ((n_l/n)*variance(left_y) + (n_r/n)*variance(right_y))

class TreeNode:
    def __init__(self, feature=None, threshold=None, left=None, right=None, value=None):
        self.feature = feature
        self.threshold = threshold
        self.left = left
        self.right = right
        self.value = value

class DecisionTree:
    def __init__(self, max_depth=None, min_samples_split=2, min_samples_leaf=1, criterion='gini', max_features=None, min_gain=0.0, random_state=None):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_samples_leaf = min_samples_leaf
        self.criterion = criterion
        self.max_features = max_features
        self.min_gain = min_gain
        self.random_state = random_state
        self.root = None
        self.n_features = 0
        self.feature_importances_ = []
        self.rng = random.Random(random_state)

    def fit(self, X, y):
        self.n_features = len(X[0])
        self.feature_importances_ = [0.0] * self.n_features
        self.root = self._grow(X, y, depth=0)
        total_imp = sum(self.feature_importances_)
        if total_imp > 0:
            self.feature_importances_ = [imp / total_imp for imp in self.feature_importances_]
        return self

    def _grow(self, X, y, depth):
        if (self.max_depth is not None and depth >= self.max_depth) or \
           len(y) < self.min_samples_split or len(set(y)) == 1:
            return TreeNode(value=Counter(y).most_common(1)[0][0])

        best_gain, best_feature, best_threshold = -1, None, None
        features = list(range(self.n_features))
        if self.max_features == 'sqrt':
            n_sub = max(1, int(math.sqrt(self.n_features)))
            features = self.rng.sample(features, n_sub)
        elif isinstance(self.max_features, int) and self.max_features > 0:
            features = self.rng.sample(features, min(self.max_features, self.n_features))

        for f_idx in features:
            values = sorted(set(x[f_idx] for x in X))
            for i in range(len(values) - 1):
                threshold = (values[i] + values[i+1]) / 2.0
                left_mask = [x[f_idx] <= threshold for x in X]
                y_l = [y[i] for i, m in enumerate(left_mask) if m]
                y_r = [y[i] for i, m in enumerate(left_mask) if not m]
                
                if len(y_l) < self.min_samples_leaf or len(y_r) < self.min_samples_leaf:
                    continue

                gain = information_gain(y, y_l, y_r, self.criterion)
                if gain > best_gain:
                    best_gain, best_feature, best_threshold = gain, f_idx, threshold

        if best_gain <= self.min_gain:
            return TreeNode(value=Counter(y).most_common(1)[0][0])

        self.feature_importances_[best_feature] += best_gain * len(y)
        left_mask = [x[best_feature] <= best_threshold for x in X]
        X_l = [X[i] for i, m in enumerate(left_mask) if m]
        y_l = [y[i] for i, m in enumerate(left_mask) if m]
        X_r = [X[i] for i, m in enumerate(left_mask) if not m]
        y_r = [y[i] for i, m in enumerate(left_mask) if not m]

        return TreeNode(
            feature=best_feature, threshold=best_threshold,
            left=self._grow(X_l, y_l, depth + 1),
            right=self._grow(X_r, y_r, depth + 1)
        )

    def predict(self, X):
        return [self._predict_one(x, self.root) for x in X]

    def _predict_one(self, x, node):
        if node.value is not None:
            return node.value
        if x[node.feature] <= node.threshold:
            return self._predict_one(x, node.left)
        return self._predict_one(x, node.right)

class RandomForest:
    def __init__(self, n_trees=100, max_depth=None, min_samples_split=2, min_samples_leaf=1, max_features='sqrt', criterion='gini', random_state=None):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.min_samples_leaf = min_samples_leaf
        self.max_features = max_features
        self.criterion = criterion
        self.random_state = random_state
        self.trees = []
        self.rng = random.Random(random_state)

    def fit(self, X, y):
        self.trees = []
        n = len(X)
        for _ in range(self.n_trees):
            indices = [self.rng.randint(0, n - 1) for _ in range(n)]
            X_boot = [X[i] for i in indices]
            y_boot = [y[i] for i in indices]
            
            tree = DecisionTree(
                max_depth=self.max_depth,
                min_samples_split=self.min_samples_split,
                min_samples_leaf=self.min_samples_leaf,
                criterion=self.criterion,
                max_features=self.max_features,
                random_state=self.rng.randint(0, 1000000)
            )
            tree.fit(X_boot, y_boot)
            self.trees.append(tree)
        return self

    def predict(self, X):
        predictions = [tree.predict(X) for tree in self.trees]
        return [Counter(preds).most_common(1)[0][0] for preds in zip(*predictions)]

def permutation_importance(model, X, y, scoring, n_repeats=5, random_state=None):
    rng = random.Random(random_state)
    baseline_score = scoring(y, model.predict(X))
    importances = []
    
    for f_idx in range(len(X[0])):
        scores = []
        for _ in range(n_repeats):
            X_perm = [row[:] for row in X]
            col = [row[f_idx] for row in X_perm]
            rng.shuffle(col)
            for i in range(len(X_perm)):
                X_perm[i][f_idx] = col[i]
            scores.append(baseline_score - scoring(y, model.predict(X_perm)))
        importances.append(sum(scores) / len(scores))
    
    return {"importances_mean": importances}