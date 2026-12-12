import math
import random
from typing import Any

class NetworkError(Exception): pass
class InputValidationError(NetworkError, ValueError): pass
class DimensionMismatchError(InputValidationError): pass
class NonFiniteValueError(InputValidationError): pass
class NetworkConfigurationError(NetworkError, ValueError): pass
class NumericalStabilityError(NetworkError, ArithmeticError): pass

def validate_finite_real(value: Any, name: str = "value") -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputValidationError(f"{name} must be a finite real number, got {type(value).__name__}")
    val = float(value)
    if not math.isfinite(val):
        raise NonFiniteValueError(f"{name} must be finite, got {val}")
    return val

def validate_vector(vec: Any, expected_len: int | None = None, name: str = "vector") -> list[float]:
    if not isinstance(vec, (list, tuple)) or len(vec) == 0:
        raise InputValidationError(f"{name} must be a non-empty sequence")
    if expected_len is not None and len(vec) != expected_len:
        raise DimensionMismatchError(f"{name} expected length {expected_len}, got {len(vec)}")
    return [validate_finite_real(v, f"{name}[{idx}]") for idx, v in enumerate(vec)]

def sigmoid(z: Any) -> float:
    val = validate_finite_real(z, "z")
    clamped = max(-500.0, min(500.0, val))
    try:
        return 1.0 / (1.0 + math.exp(-clamped))
    except OverflowError as exc:
        raise NumericalStabilityError("Sigmoid overflow") from exc

class Layer:
    def __init__(self, n_inputs: int, n_neurons: int, weights: list[list[float]] | None = None, biases: list[float] | None = None, rng: random.Random | None = None) -> None:
        if isinstance(n_inputs, bool) or not isinstance(n_inputs, int) or n_inputs <= 0:
            raise NetworkConfigurationError("n_inputs must be a positive integer")
        if isinstance(n_neurons, bool) or not isinstance(n_neurons, int) or n_neurons <= 0:
            raise NetworkConfigurationError("n_neurons must be a positive integer")
        self.n_inputs = n_inputs
        self.n_neurons = n_neurons
        if weights is not None:
            if not isinstance(weights, (list, tuple)) or len(weights) != n_neurons:
                raise DimensionMismatchError(f"weights expected {n_neurons} rows, got {len(weights) if isinstance(weights, (list, tuple)) else 'invalid'}")
            validated_weights: list[list[float]] = []
            for r_idx, row in enumerate(weights):
                validated_weights.append(validate_vector(row, expected_len=n_inputs, name=f"weights[{r_idx}]"))
            self.weights = validated_weights
        else:
            generator = rng if rng is not None else random.Random()
            self.weights = [[generator.uniform(-1.0, 1.0) for _ in range(n_inputs)] for _ in range(n_neurons)]
        if biases is not None:
            self.biases = validate_vector(biases, expected_len=n_neurons, name="biases")
        else:
            self.biases = [0.0] * n_neurons

    def forward_linear_and_activated(self, inputs: list[float]) -> tuple[list[float], list[float]]:
        x = validate_vector(inputs, expected_len=self.n_inputs, name="inputs")
        pre_act: list[float] = []
        post_act: list[float] = []
        for j in range(self.n_neurons):
            row = self.weights[j]
            z = self.biases[j]
            for i in range(self.n_inputs):
                z += row[i] * x[i]
            validate_finite_real(z, f"pre_activation[{j}]")
            a = sigmoid(z)
            pre_act.append(z)
            post_act.append(a)
        return pre_act, post_act

    def forward(self, inputs: list[float]) -> list[float]:
        _, post_act = self.forward_linear_and_activated(inputs)
        return post_act

class Network:
    def __init__(self, layers: list[Layer]) -> None:
        if not isinstance(layers, (list, tuple)) or len(layers) == 0:
            raise NetworkConfigurationError("Network requires at least one Layer")
        for idx, layer in enumerate(layers):
            if not isinstance(layer, Layer):
                raise NetworkConfigurationError(f"Element at index {idx} is not a Layer")
            if idx > 0 and layer.n_inputs != layers[idx - 1].n_neurons:
                raise NetworkConfigurationError(f"Layer {idx} n_inputs ({layer.n_inputs}) != Layer {idx - 1} n_neurons ({layers[idx - 1].n_neurons})")
        self.layers = list(layers)

    def forward(self, inputs: list[float]) -> list[float]:
        current = validate_vector(inputs, expected_len=self.layers[0].n_inputs, name="network_input")
        for layer in self.layers:
            current = layer.forward(current)
        return current

    def forward_with_trace(self, inputs: list[float]) -> dict[str, Any]:
        initial = validate_vector(inputs, expected_len=self.layers[0].n_inputs, name="network_input")
        current = list(initial)
        layer_traces: list[dict[str, Any]] = []
        for idx, layer in enumerate(self.layers):
            pre_act, post_act = layer.forward_linear_and_activated(current)
            layer_traces.append({"layer_index": idx, "pre_activation": pre_act, "post_activation": post_act})
            current = post_act
        return {"input": initial, "layers": layer_traces, "output": current}

    def count_parameters(self) -> int:
        total = 0
        for layer in self.layers:
            for row in layer.weights: total += len(row)
            total += len(layer.biases)
        return total

def build_xor_network() -> Network:
    return Network([Layer(2, 2, weights=[[20.0, 20.0], [-20.0, -20.0]], biases=[-10.0, 30.0]), Layer(2, 1, weights=[[20.0, 20.0]], biases=[-30.0])])

def build_circle_fixture(seed: int = 42, samples: int = 200) -> tuple[list[tuple[list[float], int]], Network]:
    rng = random.Random(seed)
    dataset: list[tuple[list[float], int]] = []
    for _ in range(samples):
        x, y = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        dataset.append(([x, y], 1 if (x * x + y * y) < 0.25 else 0))
    return dataset, Network([Layer(2, 8, rng=rng), Layer(8, 1, rng=rng)])

def build_rgb_network() -> Network:
    return Network([
        Layer(3, 4, weights=[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [1.0, 1.0, 1.0]], biases=[0.0, 0.0, 0.0, -1.5]),
        Layer(4, 4, weights=[[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]], biases=[0.0]*4),
        Layer(4, 2, weights=[[1.0, -1.0, 0.5, 0.0], [-0.5, 0.25, 1.0, 1.0]], biases=[0.1, -0.2])
    ])

def qai_state_vector_route(candidates: list[dict[str, Any]], allowed_ids: set[str]) -> dict[str, Any]:
    if not candidates: raise InputValidationError("candidates must not be empty")
    eligible: list[tuple[str, float]] = []
    for item in candidates:
        cid = item.get("candidate_id")
        if not isinstance(cid, str) or not cid or cid not in allowed_ids:
            raise InputValidationError(f"Unknown or policy-denied candidate_id: {cid}")
        eligible.append((cid, validate_finite_real(item.get("score"), f"score[{cid}]")))
    max_s = max(s for _, s in eligible)
    exps = [(cid, math.exp(s - max_s)) for cid, s in eligible]
    denom = sum(val for _, val in exps)
    probs = [(cid, val / denom) for cid, val in exps]
    best_cid, best_prob = sorted(probs, key=lambda pair: (-pair[1], pair[0]))[0]
    return {"selected_candidate_id": best_cid, "selected_probability": best_prob, "distribution": dict(probs)}

def evaluate_edge_admission(budget: dict[str, Any], network: Network) -> dict[str, Any]:
    params = network.count_parameters()
    payload_bytes = params * 8
    ram_budget = budget.get("ram_budget_bytes")
    measured_peak = budget.get("measured_peak_memory_bytes")
    if ram_budget is None or measured_peak is None:
        return {"parameter_count": params, "payload_bytes": payload_bytes, "admission_status": "HOLD", "reason": "UNKNOWN_BUDGET_OR_UNMEASURED_PEAK_RAM"}
    if measured_peak > ram_budget or payload_bytes > ram_budget:
        return {"parameter_count": params, "payload_bytes": payload_bytes, "admission_status": "HOLD", "reason": "INSUFFICIENT_EDGE_RAM_BUDGET"}
    return {"parameter_count": params, "payload_bytes": payload_bytes, "admission_status": "ADMITTED_STATIC_INFERENCE", "reason": "WITHIN_MEASURED_BUDGET"}
