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

def kernel_matrix(X1, X2, kernel_func):
    return [[kernel_func(x1, x2) for x2 in X2] for x1 in X1]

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
    return 2.0 / (norm + 1e-10)

def find_support_vectors(X, y, w, b, tol=1e-3):
    sv = []
    for i, x in enumerate(X):
        margin = y[i] * (dot(w, x) + b)
        if abs(margin - 1.0) <= tol:
            sv.append(i)
    return sv

class LinearSVM:
    def __init__(self, learning_rate=0.01, lambda_param=0.01, n_iters=1000, kernel='linear', degree=3, gamma=1.0):
        if learning_rate <= 0: raise ValueError("learning_rate must be > 0")
        if lambda_param < 0: raise ValueError("lambda_param must be >= 0")
        if n_iters <= 0: raise ValueError("n_iters must be > 0")
        self.lr = learning_rate
        self.lambda_param = lambda_param
        self.n_iters = n_iters
        self.kernel_name = kernel
        self.degree = degree
        self.gamma = gamma
        self.w = None
        self.b = 0.0

    def _get_kernel(self):
        if self.kernel_name == 'linear': return linear_kernel
        if self.kernel_name == 'poly': return lambda x1, x2: polynomial_kernel(x1, x2, self.degree)
        if self.kernel_name == 'rbf': return lambda x1, x2: rbf_kernel(x1, x2, self.gamma)
        raise ValueError("Unknown kernel")

    def fit(self, X, y):
        if len(X) == 0 or len(X) != len(y): raise ValueError("Invalid data length")
        if any(val not in [-1, 1] for val in y): raise ValueError("y must be -1 or 1")
        if self.kernel_name != 'linear': raise NotImplementedError("Only linear kernel supports fit")
        
        self.w = [0.0] * len(X[0])
        self.b = 0.0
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
        return self

    def predict(self, X):
        if self.w is None: raise ValueError("Model not fitted")
        return [1 if dot(x, self.w) + self.b >= 0 else -1 for x in X]

class LinearSVR:
    def __init__(self, learning_rate=0.01, lambda_param=0.01, n_iters=1000, epsilon=0.1):
        self.lr = learning_rate
        self.lambda_param = lambda_param
        self.n_iters = n_iters
        self.epsilon = epsilon
        self.w = None
        self.b = 0.0

    def fit(self, X, y):
        # FIX: Added input validation for empty list
        if len(X) == 0 or len(X) != len(y): raise ValueError("Invalid data length")
        
        self.w = [0.0] * len(X[0])
        self.b = 0.0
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
        return self

    def predict(self, X):
        if self.w is None: raise ValueError("Model not fitted")
        return [dot(x, self.w) + self.b for x in X]