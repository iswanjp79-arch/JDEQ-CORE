import math

def relu(x):
    return max(0.0, x)

def relu_deriv(x):
    return 1.0 if x > 0 else 0.0

def leaky_relu(x, alpha=0.01):
    return x if x > 0 else alpha * x

def leaky_relu_deriv(x, alpha=0.01):
    return 1.0 if x > 0 else alpha

def prelu(x, alpha):
    return x if x > 0 else alpha * x

def prelu_deriv_x(x, alpha):
    return 1.0 if x > 0 else alpha

def prelu_deriv_alpha(x):
    return 0.0 if x > 0 else x

def elu(x, alpha=1.0):
    if x > 0:
        return x
    return alpha * (math.exp(x) - 1.0)

def elu_deriv(x, alpha=1.0):
    if x > 0:
        return 1.0
    return alpha * math.exp(x)

def sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    else:
        e = math.exp(x)
        return e / (1.0 + e)

def sigmoid_deriv(x):
    s = sigmoid(x)
    return s * (1.0 - s)

def gelu_exact(x):
    return x * 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))

def gelu_exact_deriv(x):
    phi = 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))
    pdf = (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * x * x)
    return phi + x * pdf

def gelu_tanh(x):
    c = math.sqrt(2.0 / math.pi)
    return 0.5 * x * (1.0 + math.tanh(c * (x + 0.044715 * x**3)))

def gelu_tanh_deriv(x):
    c = math.sqrt(2.0 / math.pi)
    u = c * (x + 0.044715 * x**3)
    t = math.tanh(u)
    du_dx = c * (1.0 + 3.0 * 0.044715 * x**2)
    return 0.5 * (1.0 + t) + 0.5 * x * (1.0 - t**2) * du_dx

def softmax(z, T=1.0):
    if T <= 0 or not math.isfinite(T):
        raise ValueError("Temperature must be positive and finite")
    m = max(z)
    exps = [math.exp((zi - m) / T) for zi in z]
    sum_exps = sum(exps)
    return [e / sum_exps for e in exps]