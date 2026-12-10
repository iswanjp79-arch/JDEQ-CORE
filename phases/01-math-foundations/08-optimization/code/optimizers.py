"""Educational, standard-library optimizers for Phase 01 Lesson 08."""
from __future__ import annotations
import math
from typing import Callable, List, Optional, Sequence


def _num(name, value):
    try:
        r = float(value)
    except (TypeError, ValueError) as e:
        raise ValueError(f"{name} must be a finite number") from e
    if not math.isfinite(r):
        raise ValueError(f"{name} must be a finite number")
    return r


def _pos(name, value):
    r = _num(name, value)
    if r <= 0.0:
        raise ValueError(f"{name} must be > 0")
    return r


def _nonneg(name, value):
    r = _num(name, value)
    if r < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return r


def _unit(name, value):
    r = _num(name, value)
    if r < 0.0 or r >= 1.0:
        raise ValueError(f"{name} must be in [0, 1)")
    return r


def _step(step):
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("step must be a non-negative integer")
    return step


def _vec(name, values):
    if isinstance(values, (str, bytes)):
        raise ValueError(f"{name} must be a non-empty numeric sequence")
    try:
        r = [_num(f"{name}[{i}]", v) for i, v in enumerate(values)]
    except TypeError as e:
        raise ValueError(f"{name} must be a non-empty numeric sequence") from e
    if not r:
        raise ValueError(f"{name} must not be empty")
    return r


def _vecs(params, grads):
    p = _vec("params", params)
    g = _vec("grads", grads)
    if len(p) != len(g):
        raise ValueError("params and grads must have the same length")
    return p, g


def rosenbrock(params):
    p = _vec("params", params)
    if len(p) != 2:
        raise ValueError("Rosenbrock requires exactly two parameters")
    x, y = p
    return (1.0 - x) ** 2 + 100.0 * (y - x ** 2) ** 2


def rosenbrock_gradient(params):
    p = _vec("params", params)
    if len(p) != 2:
        raise ValueError("Rosenbrock requires exactly two parameters")
    x, y = p
    residual = y - x ** 2
    df_dx = -2.0 * (1.0 - x) - 400.0 * x * residual
    df_dy = 200.0 * residual
    return [df_dx, df_dy]


class GradientDescent:
    def __init__(self, lr=0.001):
        self.lr = _pos("lr", lr)

    def step(self, params, grads, learning_rate=None):
        p, g = _vecs(params, grads)
        rate = self.lr if learning_rate is None else _nonneg("learning_rate", learning_rate)
        return [v - rate * gr for v, gr in zip(p, g)]


class SGDMomentum:
    def __init__(self, lr=0.001, momentum=0.9):
        self.lr = _pos("lr", lr)
        self.momentum = _unit("momentum", momentum)
        self.velocity = None

    def step(self, params, grads, learning_rate=None):
        p, g = _vecs(params, grads)
        rate = self.lr if learning_rate is None else _nonneg("learning_rate", learning_rate)
        if self.velocity is None:
            self.velocity = [0.0] * len(p)
        if len(self.velocity) != len(p):
            raise ValueError("parameter dimension changed after optimizer initialization")
        self.velocity = [self.momentum * v + gr for v, gr in zip(self.velocity, g)]
        return [v - rate * vel for v, vel in zip(p, self.velocity)]


class Adam:
    def __init__(self, lr=0.001, beta1=0.9, beta2=0.999, epsilon=1e-8):
        self.lr = _pos("lr", lr)
        self.beta1 = _unit("beta1", beta1)
        self.beta2 = _unit("beta2", beta2)
        self.epsilon = _pos("epsilon", epsilon)
        self.m = None
        self.v = None
        self.t = 0

    def step(self, params, grads, learning_rate=None):
        p, g = _vecs(params, grads)
        rate = self.lr if learning_rate is None else _nonneg("learning_rate", learning_rate)
        if self.m is None or self.v is None:
            self.m = [0.0] * len(p)
            self.v = [0.0] * len(p)
        if len(self.m) != len(p):
            raise ValueError("parameter dimension changed after optimizer initialization")
        self.t += 1
        self.m = [self.beta1 * old + (1.0 - self.beta1) * gr for old, gr in zip(self.m, g)]
        self.v = [self.beta2 * old + (1.0 - self.beta2) * (gr ** 2) for old, gr in zip(self.v, g)]
        m_hat = [val / (1.0 - self.beta1 ** self.t) for val in self.m]
        v_hat = [val / (1.0 - self.beta2 ** self.t) for val in self.v]
        return [val - rate * mh / (math.sqrt(vh) + self.epsilon) for val, mh, vh in zip(p, m_hat, v_hat)]


class StepDecay:
    def __init__(self, initial_lr, step_size, gamma):
        self.initial_lr = _pos("initial_lr", initial_lr)
        if isinstance(step_size, bool) or not isinstance(step_size, int) or step_size <= 0:
            raise ValueError("step_size must be a positive integer")
        self.step_size = step_size
        self.gamma = _pos("gamma", gamma)
        if self.gamma > 1.0:
            raise ValueError("gamma must be <= 1 for a decay schedule")

    def __call__(self, step):
        idx = _step(step)
        return self.initial_lr * (self.gamma ** (idx // self.step_size))


class ExponentialDecay:
    def __init__(self, initial_lr, decay_rate):
        self.initial_lr = _pos("initial_lr", initial_lr)
        self.decay_rate = _pos("decay_rate", decay_rate)
        if self.decay_rate > 1.0:
            raise ValueError("decay_rate must be <= 1 for a decay schedule")

    def __call__(self, step):
        idx = _step(step)
        return self.initial_lr * (self.decay_rate ** idx)


class CosineAnnealing:
    def __init__(self, initial_lr, total_steps, min_lr=0.0):
        self.initial_lr = _pos("initial_lr", initial_lr)
        if isinstance(total_steps, bool) or not isinstance(total_steps, int) or total_steps <= 0:
            raise ValueError("total_steps must be a positive integer")
        self.total_steps = total_steps
        self.min_lr = _num("min_lr", min_lr)
        if self.min_lr < 0.0 or self.min_lr > self.initial_lr:
            raise ValueError("min_lr must be between 0 and initial_lr")

    def __call__(self, step):
        idx = min(_step(step), self.total_steps)
        progress = idx / self.total_steps
        return self.min_lr + 0.5 * (self.initial_lr - self.min_lr) * (1.0 + math.cos(math.pi * progress))


class WarmupCosineSchedule:
    def __init__(self, initial_lr, warmup_steps, total_steps, min_lr=0.0):
        self.initial_lr = _pos("initial_lr", initial_lr)
        if isinstance(warmup_steps, bool) or not isinstance(warmup_steps, int) or warmup_steps <= 0:
            raise ValueError("warmup_steps must be a positive integer")
        if isinstance(total_steps, bool) or not isinstance(total_steps, int) or total_steps <= warmup_steps:
            raise ValueError("total_steps must be greater than warmup_steps")
        self.warmup_steps = warmup_steps
        self.total_steps = total_steps
        self.min_lr = _num("min_lr", min_lr)
        if self.min_lr < 0.0 or self.min_lr > self.initial_lr:
            raise ValueError("min_lr must be between 0 and initial_lr")

    def __call__(self, step):
        idx = _step(step)
        if idx < self.warmup_steps:
            return self.initial_lr * (idx + 1) / self.warmup_steps
        decay_steps = self.total_steps - self.warmup_steps
        progress = min(idx - self.warmup_steps, decay_steps) / decay_steps
        return self.min_lr + 0.5 * (self.initial_lr - self.min_lr) * (1.0 + math.cos(math.pi * progress))


def optimize(optimizer, func, grad_func, start, steps=5000, schedule=None):
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("steps must be a non-negative integer")
    if not callable(func) or not callable(grad_func):
        raise ValueError("func and grad_func must be callable")
    params = _vec("start", start)
    if not math.isfinite(float(func(params))):
        raise FloatingPointError("objective is not finite at the starting point")
    history = [params[:]]
    for step_index in range(steps):
        grads = _vec("gradient", grad_func(params))
        rate = None if schedule is None else _nonneg("scheduled learning rate", schedule(step_index))
        params = optimizer.step(params, grads, learning_rate=rate)
        loss = float(func(params))
        if not math.isfinite(loss):
            raise FloatingPointError(f"objective became non-finite at step {step_index + 1}")
        history.append(params[:])
    return history