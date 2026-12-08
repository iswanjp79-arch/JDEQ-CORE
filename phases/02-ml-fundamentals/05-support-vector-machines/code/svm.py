import math

def dot(v1, v2):
    return sum(x * y for x, y in zip(v1, v2))

def linear_kernel(x1, x2):
    return dot(x1, x2)

def polynomial_kernel(x1, x2, degree=3, coef0=1):
    return (dot(x1, x2) + coef0) ** degree

def rbf_kernel(x1, x2, gamma=1.0):
    dist = sum((a - b) ** 2 for a, b in zip(x1, x2))
    return math.exp(-gamma * dist)

def kernel_matrix(X1, X2, kernel_func, max_samples=500):
    if len(X1) > max_samples or len(X2) > max_samples:
        raise ValueError(f"Dataset size exceeds max_samples limit ({max_samples})")
    return [[kernel_func(x1, x2) for x2 in X2] for x1 in X1]

def convert_labels(y, source='01', target='pm1'):
    result = []
    for val in y:
        if source == '01' and target == 'pm1':
            if val == 1: result.append(1)
            elif val == 0: result.append(-1)
            else: raise ValueError("Label not in {0,1}")
        elif source == 'pm1' and target == '01':
            if val == 1: result.append(1)
            elif val == -1: result.append(0)
            else: raise ValueError("Label not in {-1,1}")
        else:
            raise ValueError("Unsupported conversion")
    return result

def hinge_loss(y_true, y_pred):
    if len(y_true) != len(y_pred): raise ValueError("Mismatched lengths")
    return sum(max(0, 1 - y * y_p) for y, y_p in zip(y_true, y_pred)) / len(y_true)

def logistic_loss(y_true, y_pred):
    if len(y_true) != len(y_pred): raise ValueError("Mismatched lengths")
    loss = 0
    for y, y_p in zip(y_true, y_pred):
        z = y * y_p
        if z >= 0:
            loss += math.log(1 + math.exp(-z))
        else:
            loss += -z + math.log(1 + math.exp(z))
    return loss / len(y_true)

def margin_width(w):
    norm = math.sqrt(dot(w, w))
    if norm == 0:
        raise ValueError("Weight vector cannot be all zeros")
    return 2.0 / norm

def find_support_vectors(X, y, w, b, tol=1e-3):
    sv = []
    for i, x in enumerate(X):
        margin = y[i] * (dot(w, x) + b)
        if abs(margin - 1.0) <= tol:
            sv.append(i)
    return sv

# FIX: Separated validation logic for X and y based on context
def _validate_input(X, y=None, fit=True):
    if not X: raise ValueError("Empty input data")
    if fit:
        if not y: raise ValueError("Empty labels")
        if len(X) != len(y): raise ValueError("Mismatched lengths of X and y")
    
    if not isinstance(X[0], (list, tuple)): raise ValueError("X must be a 2D array")
    n_features = len(X[0])
    for row in X:
        if len(row) != n_features: raise ValueError("Inconsistent feature dimensions")
        for val in row:
            if not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val):
                raise ValueError("Non-finite value detected in X")
                
    if fit:
        for val in y:
            if not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val):
                raise ValueError("Non-finite value detected in y")

class LinearSVM:
    def __init__(self, learning_rate=0.01, lambda_param=0.01, n_iters=1000):
        if learning_rate <= 0: raise ValueError("learning_rate must be > 0")
        if lambda_param < 0: raise ValueError("lambda_param must be >= 0")
        if n_iters <= 0: raise ValueError("n_iters must be > 0")
        self.lr = learning_rate
        self.lambda_param = lambda_param
        self.n_iters = n_iters
        self.w = None
        self.b = 0.0
        self.loss_history = []

    def decision_function(self, X):
        if self.w is None: raise ValueError("Model not fitted")
        return [dot(x, self.w) + self.b for x in X]

    def fit(self, X, y):
        _validate_input(X, y, fit=True)
        if any(val not in [-1, 1] for val in y): raise ValueError("y must be -1 or 1")
        
        self.w = [0.0] * len(X[0])
        self.b = 0.0
        self.loss_history = []
        
        for _ in range(self.n_iters):
            for i in range(len(X)):
                condition = y[i] * (dot(X[i], self.w) + self.b) >= 1
                if condition:
                    for j in range(len(self.w)):
                        self.w[j] -= self.lr * (2 * self.lambda_param * self.w[j])
                else:
                    for j in range(len(self.w)):
                        self.w[j] -= self.lr * (2 * self.lambda_param * self.w[j] - X[i][j] * y[i])
                    self.b += self.lr * y[i]
            
            # Catat loss setiap iterasi
            preds = self.decision_function(X)
            self.loss_history.append(hinge_loss(y, preds))
            
        return self

    def predict(self, X):
        if self.w is None: raise ValueError("Model not fitted")
        _validate_input(X, fit=False)
        if len(X[0]) != len(self.w): raise ValueError("Feature mismatch")
        return [1 if val >= 0 else -1 for val in self.decision_function(X)]

class LinearSVR:
    def __init__(self, learning_rate=0.01, lambda_param=0.01, n_iters=1000, epsilon=0.1):
        if learning_rate <= 0: raise ValueError("learning_rate must be > 0")
        if lambda_param < 0: raise ValueError("lambda_param must be >= 0")
        if n_iters <= 0: raise ValueError("n_iters must be > 0")
        if epsilon <= 0: raise ValueError("epsilon must be > 0")
        self.lr = learning_rate
        self.lambda_param = lambda_param
        self.n_iters = n_iters
        self.epsilon = epsilon
        self.w = None
        self.b = 0.0
        self.loss_history = []

    def epsilon_loss(self, y_true, y_pred):
        if len(y_true) != len(y_pred): raise ValueError("Mismatched lengths")
        return sum(max(0, abs(y - y_p) - self.epsilon) for y, y_p in zip(y_true, y_pred)) / len(y_true)

    def fit(self, X, y):
        _validate_input(X, y, fit=True)
        self.w = [0.0] * len(X[0])
        self.b = 0.0
        self.loss_history = []
        
        for _ in range(self.n_iters):
            for i in range(len(X)):
                y_pred = dot(X[i], self.w) + self.b
                err = y_pred - y[i]
                if err > self.epsilon:
                    for j in range(len(self.w)):
                        self.w[j] -= self.lr * (2 * self.lambda_param * self.w[j] + X[i][j])
                    self.b -= self.lr
                elif err < -self.epsilon:
                    for j in range(len(self.w)):
                        self.w[j] -= self.lr * (2 * self.lambda_param * self.w[j] - X[i][j])
                    self.b += self.lr
                else:
                    for j in range(len(self.w)):
                        self.w[j] -= self.lr * (2 * self.lambda_param * self.w[j])
            
            preds = [dot(x, self.w) + self.b for x in X]
            self.loss_history.append(self.epsilon_loss(y, preds))
            
        return self

    def predict(self, X):
        if self.w is None: raise ValueError("Model not fitted")
        _validate_input(X, fit=False)
        if len(X[0]) != len(self.w): raise ValueError("Feature mismatch")
        return [dot(x, self.w) + self.b for x in X]