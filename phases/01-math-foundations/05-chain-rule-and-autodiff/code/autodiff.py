import math
import random

class Value:
    def __init__(self, data, children=(), op=''):
        self.data = data
        self.grad = 0.0
        self._backward = lambda: None
        self._prev = set(children)
        self._op = op

    def __add__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data + other.data, (self, other), '+')
        def _backward():
            self.grad += out.grad
            other.grad += out.grad
        out._backward = _backward
        return out

    def __radd__(self, other):
        return self + other

    def __mul__(self, other):
        other = other if isinstance(other, Value) else Value(other)
        out = Value(self.data * other.data, (self, other), '*')
        def _backward():
            self.grad += other.data * out.grad
            other.grad += self.data * out.grad
        out._backward = _backward
        return out

    def __rmul__(self, other):
        return self * other

    def __neg__(self):
        return self * -1

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __pow__(self, other):
        assert isinstance(other, (int, float)), "only supporting int/float powers for now"
        out = Value(self.data ** other, (self,), f'**{other}')
        def _backward():
            self.grad += other * (self.data ** (other - 1)) * out.grad
        out._backward = _backward
        return out

    def __truediv__(self, other):
        return self * (other ** -1)

    def __rtruediv__(self, other):
        return other * (self ** -1)

    def relu(self):
        out = Value(max(0.0, self.data), (self,), 'relu')
        def _backward():
            self.grad += (1.0 if out.data > 0 else 0.0) * out.grad
        out._backward = _backward
        return out

    def tanh(self):
        x = self.data
        t = math.tanh(x)
        out = Value(t, (self,), 'tanh')
        def _backward():
            self.grad += (1 - t**2) * out.grad
        out._backward = _backward
        return out

    def exp(self):
        x = self.data
        e = math.exp(x)
        out = Value(e, (self,), 'exp')
        def _backward():
            self.grad += e * out.grad
        out._backward = _backward
        return out

    def log(self):
        x = self.data
        out = Value(math.log(x), (self,), 'log')
        def _backward():
            self.grad += (1.0 / x) * out.grad
        out._backward = _backward
        return out

    def backward(self):
        topo = []
        visited = set()
        def build_topo(v):
            if v not in visited:
                visited.add(v)
                for child in v._prev:
                    build_topo(child)
                topo.append(v)
        build_topo(self)
        self.grad = 1.0
        for node in reversed(topo):
            node._backward()

class Dual:
    def __init__(self, val, der=0.0):
        self.val = val
        self.der = der
    def __add__(self, other):
        other = other if isinstance(other, Dual) else Dual(other)
        return Dual(self.val + other.val, self.der + other.der)
    def __radd__(self, other):
        return self + other
    def __mul__(self, other):
        other = other if isinstance(other, Dual) else Dual(other)
        return Dual(self.val * other.val, self.der * other.val + self.val * other.der)
    def __rmul__(self, other):
        return self * other
    def __neg__(self):
        return Dual(-self.val, -self.der)
    def __sub__(self, other):
        return self + (-other)
    def __rsub__(self, other):
        return other + (-self)
    def __truediv__(self, other):
        other = other if isinstance(other, Dual) else Dual(other)
        return Dual(self.val / other.val, (self.der * other.val - self.val * other.der) / (other.val ** 2))
    def __rtruediv__(self, other):
        return Dual(other) / self
    def __pow__(self, other):
        return Dual(self.val ** other, other * (self.val ** (other - 1)) * self.der)
    def sin(self):
        return Dual(math.sin(self.val), math.cos(self.val) * self.der)
    def cos(self):
        return Dual(math.cos(self.val), -math.sin(self.val) * self.der)
    def tanh(self):
        t = math.tanh(self.val)
        return Dual(t, (1 - t**2) * self.der)
    def exp(self):
        e = math.exp(self.val)
        return Dual(e, e * self.der)
    def log(self):
        return Dual(math.log(self.val), (1.0 / self.val) * self.der)

class Neuron:
    def __init__(self, nin):
        self.w = [Value(random.uniform(-1, 1)) for _ in range(nin)]
        self.b = Value(0.0)
    def __call__(self, x):
        act = sum((wi * xi for wi, xi in zip(self.w, x)), self.b)
        return act.tanh()
    def parameters(self):
        return self.w + [self.b]

class Layer:
    def __init__(self, nin, nout):
        self.neurons = [Neuron(nin) for _ in range(nout)]
    def __call__(self, x):
        return [n(x) for n in self.neurons]
    def parameters(self):
        return [p for n in self.neurons for p in n.parameters()]

class MLP:
    def __init__(self, sizes):
        self.layers = [Layer(sizes[i], sizes[i+1]) for i in range(len(sizes)-1)]
    def __call__(self, x):
        for layer in self.layers:
            x = layer(x)
        return x[0] if len(x) == 1 else x
    def parameters(self):
        return [p for layer in self.layers for p in layer.parameters()]

def gradient_check(expr_fn, x_val, h=1e-7):
    x = Value(x_val)
    y = expr_fn(x)
    y.backward()
    autodiff_grad = x.grad
    y_plus = expr_fn(Value(x_val + h)).data
    y_minus = expr_fn(Value(x_val - h)).data
    numerical_grad = (y_plus - y_minus) / (2 * h)
    diff = abs(autodiff_grad - numerical_grad)
    return autodiff_grad, numerical_grad, diff

if __name__ == "__main__":
    x1 = Value(2.0)
    x2 = Value(3.0)
    y = (x1 * x2 + 1).relu()
    y.backward()
    print(f"Manual check: y = {y.data}, dy/dx1 = {x1.grad}, dy/dx2 = {x2.grad}")

    def expr(x):
        return (x ** 3 + x * 2 + 1).tanh()
    ad, num, diff = gradient_check(expr, 0.5)
    print(f"Gradient check: autodiff = {ad:.8f}, numerical = {num:.8f}, diff = {diff:.2e}")

    d = Dual(2.0, 1.0)
    res_d = (d * d + d).tanh()
    v = Value(2.0)
    res_v = (v * v + v).tanh()
    res_v.backward()
    print(f"Dual parity: dual_der = {res_d.der:.8f}, value_grad = {v.grad:.8f}")

    random.seed(42)
    model = MLP([2, 4, 1])
    xs = [[0.0, 0.0], [0.0, 1.0], [1.0, 0.0], [1.0, 1.0]]
    ys = [-1.0, 1.0, 1.0, -1.0]

    for step in range(100):
        preds = [model(x) for x in xs]
        loss = sum((p - y) ** 2 for p, y in zip(preds, ys))
        for p in model.parameters():
            p.grad = 0.0
        loss.backward()
        lr = 0.05
        for p in model.parameters():
            p.data -= lr * p.grad

    print("XOR predictions after training:")
    for x, y in zip(xs, ys):
        pred = model(x).data
        print(f"  input={x}, target={y}, pred={pred:.3f}")
