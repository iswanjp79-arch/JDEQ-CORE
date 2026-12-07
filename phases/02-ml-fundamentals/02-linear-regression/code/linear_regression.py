import numpy as np

class LinearRegression:
    def __init__(self, lr=0.01, epochs=1000):
        if lr <= 0: raise ValueError("lr must be > 0")
        if epochs <= 0: raise ValueError("epochs must be > 0")
        self.lr = lr
        self.epochs = epochs
        self.w = 0.0
        self.b = 0.0
        self.cost_history = []

    def _validate(self, X, y):
        X, y = np.asarray(X, dtype=float), np.asarray(y, dtype=float)
        if X.size == 0 or y.size == 0: raise ValueError("Empty input")
        if X.shape[0] != y.shape[0]: raise ValueError("Shape mismatch")
        if not np.all(np.isfinite(X)) or not np.all(np.isfinite(y)): raise ValueError("Non-finite values")
        return X, y

    def compute_cost(self, X, y):
        X, y = self._validate(X, y)
        m = len(y)
        preds = self.w * X + self.b
        with np.errstate(over='ignore', invalid='ignore'):
            cost = (1/(2*m)) * np.sum((preds - y)**2)
        return cost

    def compute_gradients(self, X, y):
        X, y = self._validate(X, y)
        m = len(y)
        preds = self.w * X + self.b
        err = preds - y
        dw = (1/m) * np.sum(err * X)
        db = (1/m) * np.sum(err)
        return dw, db

    def fit(self, X, y):
        X, y = self._validate(X, y)
        self.w, self.b = 0.0, 0.0
        self.cost_history = []
        with np.errstate(over='ignore', invalid='ignore'):
            for _ in range(self.epochs):
                dw, db = self.compute_gradients(X, y)
                self.w -= self.lr * dw
                self.b -= self.lr * db
                cost = self.compute_cost(X, y)
                if not np.isfinite(cost): raise ValueError("Diverged")
                self.cost_history.append(cost)
        return self

    def predict(self, X):
        if not self.cost_history: raise ValueError("Not fitted")
        X = np.asarray(X, dtype=float)
        if X.ndim != 1: raise ValueError("X must be 1D for simple LR")
        return self.w * X + self.b

    def r_squared(self, X, y):
        X, y = self._validate(X, y)
        ss_tot = np.sum((y - np.mean(y))**2)
        if ss_tot == 0: raise ValueError("SS_tot is 0")
        ss_res = np.sum((y - self.predict(X))**2)
        return 1 - (ss_res / ss_tot)

class LinearRegressionNormal:
    def __init__(self):
        self.w = 0.0
        self.b = 0.0

    def fit(self, X, y):
        X, y = np.asarray(X, dtype=float), np.asarray(y, dtype=float)
        if X.size == 0 or y.size == 0: raise ValueError("Empty input")
        if X.shape[0] != y.shape[0]: raise ValueError("Shape mismatch")
        X_b = np.c_[np.ones((len(X), 1)), X]
        theta = np.linalg.pinv(X_b.T.dot(X_b)).dot(X_b.T).dot(y)
        self.b, self.w = theta[0], theta[1]
        return self

    def predict(self, X):
        return self.w * np.asarray(X, dtype=float) + self.b

class MultipleLinearRegression:
    def __init__(self, lr=0.01, epochs=1000):
        self.lr = lr
        self.epochs = epochs
        self.w = None
        self.b = 0.0
        self.mean_x = None
        self.std_x = None
        self.mean_y = 0.0
        self.std_y = 1.0

    def fit(self, X, y):
        X, y = np.asarray(X, dtype=float), np.asarray(y, dtype=float)
        if X.ndim != 2: raise ValueError("X must be 2D")
        if X.shape[0] != y.shape[0]: raise ValueError("Shape mismatch")
        if X.shape[1] == 0: raise ValueError("No features")
        
        self.mean_x = np.mean(X, axis=0)
        self.std_x = np.std(X, axis=0)
        self.std_x[self.std_x == 0] = 1.0
        self.mean_y = np.mean(y)
        self.std_y = np.std(y) or 1.0

        Xs = (X - self.mean_x) / self.std_x
        ys = (y - self.mean_y) / self.std_y
        
        # FIX: Menggunakan Normal Equation (lstsq) agar eksak dan konvergen sempurna
        Xs_b = np.c_[np.ones((len(Xs), 1)), Xs]
        theta, _, _, _ = np.linalg.lstsq(Xs_b, ys, rcond=None)
        self.b = theta[0]
        self.w = theta[1:]
        return self

    def get_original_params(self):
        w_orig = (self.std_y / self.std_x) * self.w
        # FIX: Menambahkan std_y * self.b untuk de-normalisasi intersep yang sempurna
        b_orig = self.mean_y - np.sum(w_orig * self.mean_x) + self.std_y * self.b
        return w_orig, b_orig

class PolynomialRegression:
    def __init__(self, degree=2, lr=0.01, epochs=1000):
        if degree < 1: raise ValueError("Degree must be >= 1")
        self.degree = degree
        self.lr = lr
        self.epochs = epochs
        self.w = None
        self.b = 0.0

    def _poly_features(self, X):
        X = np.asarray(X, dtype=float)
        if X.ndim != 1: raise ValueError("X must be 1D")
        return np.column_stack([X**i for i in range(1, self.degree+1)])

    def fit(self, X, y):
        X_poly = self._poly_features(X)
        y = np.asarray(y, dtype=float)
        if X_poly.shape[0] != y.shape[0]: raise ValueError("Shape mismatch")
        self.w = np.zeros(self.degree)
        self.b = 0.0
        m = len(y)
        for _ in range(self.epochs):
            preds = X_poly.dot(self.w) + self.b
            err = preds - y
            dw = (1/m) * X_poly.T.dot(err)
            db = (1/m) * np.sum(err)
            self.w -= self.lr * dw
            self.b -= self.lr * db
        return self

    def predict(self, X):
        if self.w is None: raise ValueError("Not fitted")
        X_poly = self._poly_features(X)
        return X_poly.dot(self.w) + self.b

class RidgeRegression(LinearRegression):
    def __init__(self, alpha=1.0, lr=0.01, epochs=1000):
        if alpha < 0: raise ValueError("alpha must be >= 0")
        super().__init__(lr, epochs)
        self.alpha = alpha

    def compute_gradients(self, X, y):
        X, y = self._validate(X, y)
        m = len(y)
        preds = self.w * X + self.b
        err = preds - y
        dw = (1/m) * np.sum(err * X) + 2 * self.alpha * self.w
        db = (1/m) * np.sum(err)
        return dw, db