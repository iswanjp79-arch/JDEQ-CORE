import math
import random
from typing import Dict, List


class Perceptron:
    def __init__(self, n_inputs: int = 2, seed: int = 42, learning_rate: float = 0.1):
        self.n_inputs = n_inputs
        self.lr = learning_rate
        rng = random.Random(seed)
        self.weights = [rng.uniform(-0.5, 0.5) for _ in range(n_inputs)]
        self.bias = rng.uniform(-0.5, 0.5)

    def weighted_sum(self, x: List[float]) -> float:
        if len(x) != self.n_inputs:
            raise ValueError(f"Invalid shape: expected {self.n_inputs}, got {len(x)}")
        for val in x:
            if not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val):
                raise ValueError("Non-finite input (NaN/Inf) rejected")
        return sum(w * xi for w, xi in zip(self.weights, x)) + self.bias

    def predict(self, x: List[float]) -> int:
        return 1 if self.weighted_sum(x) >= 0.0 else 0

    def fit(self, X: List[List[float]], y: List[int], epochs: int = 100) -> None:
        for _ in range(epochs):
            errors = 0
            for xi, yi in zip(X, y):
                pred = self.predict(xi)
                err = yi - pred
                if err != 0:
                    errors += 1
                    for i in range(self.n_inputs):
                        self.weights[i] += self.lr * err * xi[i]
                    self.bias += self.lr * err
            if errors == 0:
                break


class ConstructiveXORNetwork:
    """Deterministic 2-layer threshold network composing OR, NAND, and AND."""

    def __init__(self):
        self.or_gate = Perceptron(n_inputs=2)
        self.or_gate.weights = [1.0, 1.0]
        self.or_gate.bias = -0.5

        self.nand_gate = Perceptron(n_inputs=2)
        self.nand_gate.weights = [-1.0, -1.0]
        self.nand_gate.bias = 1.5

        self.and_gate = Perceptron(n_inputs=2)
        self.and_gate.weights = [1.0, 1.0]
        self.and_gate.bias = -1.5

    def predict(self, x: List[float]) -> int:
        h_or = float(self.or_gate.predict(x))
        h_nand = float(self.nand_gate.predict(x))
        return self.and_gate.predict([h_or, h_nand])


class MultilayerPerceptron:
    """Two-layer sigmoid network trained via Binary Cross-Entropy backpropagation."""

    def __init__(self, n_inputs: int = 2, n_hidden: int = 4, seed: int = 42):
        self.n_inputs = n_inputs
        self.n_hidden = n_hidden
        rng = random.Random(seed)
        self.w1 = [[rng.uniform(-1.5, 1.5) for _ in range(n_inputs)] for _ in range(n_hidden)]
        self.b1 = [rng.uniform(-1.0, 1.0) for _ in range(n_hidden)]
        self.w2 = [rng.uniform(-1.5, 1.5) for _ in range(n_hidden)]
        self.b2 = rng.uniform(-0.5, 0.5)
        self.final_loss = float("inf")

    @staticmethod
    def _sigmoid(z: float) -> float:
        if z >= 0.0:
            return 1.0 / (1.0 + math.exp(-z))
        ez = math.exp(z)
        return ez / (1.0 + ez)

    def predict_proba(self, x: List[float]) -> float:
        if len(x) != self.n_inputs:
            raise ValueError("Invalid input shape")
        for val in x:
            if not isinstance(val, (int, float)) or math.isnan(val) or math.isinf(val):
                raise ValueError("Non-finite input rejected")
        h = [
            self._sigmoid(sum(self.w1[i][j] * x[j] for j in range(self.n_inputs)) + self.b1[i])
            for i in range(self.n_hidden)
        ]
        return self._sigmoid(sum(self.w2[i] * h[i] for i in range(self.n_hidden)) + self.b2)

    def predict(self, x: List[float]) -> int:
        return 1 if self.predict_proba(x) >= 0.5 else 0

    def fit(self, X: List[List[float]], y: List[int], epochs: int = 5000, lr: float = 0.5) -> float:
        eps = 1e-12
        for _ in range(epochs):
            total_loss = 0.0
            for xi, yi in zip(X, y):
                z1 = [sum(self.w1[i][j] * xi[j] for j in range(self.n_inputs)) + self.b1[i] for i in range(self.n_hidden)]
                h = [self._sigmoid(z) for z in z1]
                z2 = sum(self.w2[i] * h[i] for i in range(self.n_hidden)) + self.b2
                out = self._sigmoid(z2)

                p = min(max(out, eps), 1.0 - eps)
                total_loss += -(yi * math.log(p) + (1 - yi) * math.log(1.0 - p))

                # Binary Cross-Entropy gradient eliminates output sigmoid saturation
                d_z2 = out - yi
                d_h = [d_z2 * self.w2[i] * h[i] * (1.0 - h[i]) for i in range(self.n_hidden)]

                for i in range(self.n_hidden):
                    self.w2[i] -= lr * d_z2 * h[i]
                self.b2 -= lr * d_z2

                for i in range(self.n_hidden):
                    for j in range(self.n_inputs):
                        self.w1[i][j] -= lr * d_h[i] * xi[j]
                    self.b1[i] -= lr * d_h[i]

            self.final_loss = total_loss / len(X)
            if self.final_loss < 0.005:
                break
        return self.final_loss


class DeterministicPolicyGate:
    BLOCKED_TOKENS = ("NODE-05", "INFINIX", "03_VAULT_KEYS", "04_L4_DATA_VAULT", "CHAIN.JSONL")

    @classmethod
    def check(cls, target_id: str) -> bool:
        upper = target_id.strip().upper()
        return not any(tok in upper for tok in cls.BLOCKED_TOKENS)


class SynapticGatekeeper:
    """Advisory workload router; cannot override DeterministicPolicyGate or L0."""

    def __init__(self, model_version: str = "v1.0.0", ttl: float = 10.0):
        if model_version != "v1.0.0":
            raise ValueError(f"Unknown model version: {model_version}")
        self.model_version = model_version
        self.ttl = ttl
        self.perceptron = Perceptron(n_inputs=6, seed=42)

    def route(self, telemetry: List[float], timestamp: float, current_time: float, node_id: str) -> Dict[str, object]:
        if not DeterministicPolicyGate.check(node_id):
            return {"decision": "BLOCKED", "reason": "Protected policy target rejected", "advisory_only": True}
        if (current_time - timestamp) > self.ttl:
            return {"decision": "HOLD", "reason": "Stale telemetry TTL exceeded", "advisory_only": True}
        if len(telemetry) != 6:
            return {"decision": "REJECTED", "reason": "Invalid 6D telemetry shape", "advisory_only": True}
        for v in telemetry:
            if not isinstance(v, (int, float)) or math.isnan(v) or math.isinf(v):
                return {"decision": "REJECTED", "reason": "Non-finite telemetry value", "advisory_only": True}

        score = self.perceptron.weighted_sum(telemetry)
        recommendation = "OFFLOAD_CANDIDATE" if score >= 0.0 else "LOCAL_EXECUTION"
        return {
            "decision": recommendation,
            "score": round(score, 6),
            "model_version": self.model_version,
            "advisory_only": True,
            "requires_l0_or_policy_airlock": True,
        }
