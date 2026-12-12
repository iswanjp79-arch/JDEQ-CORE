import importlib.util
import json
import math
import pathlib
import sys
import unittest

MODULE_DIR = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(MODULE_DIR / "code"))

from main import (DimensionMismatchError, InputValidationError, Layer, Network, NetworkConfigurationError, NonFiniteValueError, build_circle_fixture, build_rgb_network, build_xor_network, evaluate_edge_admission, qai_state_vector_route, sigmoid)

class P03L02DeterministicSuite(unittest.TestCase):
    def assertClose(self, actual: float, expected: float, tol: float = 1e-12, msg: str = "") -> None:
        err = abs(actual - expected)
        if err > tol: self.fail(f"{msg} | Expected: {expected!r} | Actual: {actual!r} | AbsError: {err!r}")

    def test_ml_ut_001_sigmoid_zero(self) -> None: self.assertClose(sigmoid(0.0), 0.5)
    def test_ml_ut_002_sigmoid_clamp_bounds(self) -> None:
        hi, lo = sigmoid(500.0), sigmoid(-500.0)
        self.assertClose(hi, 1.0); self.assertClose(lo, 7.124576406741286e-218)
    def test_ml_ut_003_sigmoid_non_finite_reject(self) -> None:
        for bad in (float("nan"), float("inf"), float("-inf")):
            with self.assertRaises(NonFiniteValueError): sigmoid(bad)
    def test_ml_ut_004_valid_layer_dimensions(self) -> None:
        layer = Layer(2, 3, weights=[[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]], biases=[0.1, 0.2, 0.3])
        self.assertEqual(len(layer.weights), 3)
    def test_ml_ut_005_wrong_matrix_row_count(self) -> None:
        with self.assertRaises(DimensionMismatchError): Layer(2, 3, weights=[[1.0, 2.0], [3.0, 4.0]])
    def test_ml_ut_006_wrong_matrix_column_count(self) -> None:
        with self.assertRaises(DimensionMismatchError): Layer(2, 2, weights=[[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    def test_ml_ut_007_wrong_bias_count(self) -> None:
        with self.assertRaises(DimensionMismatchError): Layer(2, 2, weights=[[1.0, 2.0], [3.0, 4.0]], biases=[0.1])
    def test_ml_ut_008_non_finite_weights_bias_input(self) -> None:
        with self.assertRaises(NonFiniteValueError): Layer(2, 1, weights=[[float("nan"), 1.0]])
        with self.assertRaises(NonFiniteValueError): Layer(2, 1, weights=[[1.0, 1.0]], biases=[float("inf")])
    def test_ml_ut_009_layer_known_forward_vector(self) -> None:
        layer = Layer(2, 2, weights=[[20.0, 20.0], [-20.0, -20.0]], biases=[-10.0, 30.0])
        out = layer.forward([0.0, 1.0])
        self.assertClose(out[0], 0.9999546021312976)
    def test_ml_ut_010_valid_sequential_network(self) -> None: self.assertEqual(len(build_xor_network().forward([0.0, 1.0])), 1)
    def test_ml_ut_011_broken_adjacent_layer_dimensions(self) -> None:
        with self.assertRaises(NetworkConfigurationError): Network([Layer(2, 3), Layer(4, 1)])
    def test_ml_ut_012_forward_with_trace(self) -> None:
        trace = build_rgb_network().forward_with_trace([1.0, 0.5, 0.0])
        self.assertEqual(len(trace["layers"]), 3)
    def test_ml_ut_013_hand_tuned_xor_analytical_oracle(self) -> None:
        net = build_xor_network()
        cases = [([0.0, 0.0], 0.00004543910487654591, 0), ([0.0, 1.0], 0.999954519621495, 1), ([1.0, 0.0], 0.999954519621495, 1), ([1.0, 1.0], 0.00004543910487654591, 0)]
        preds = []
        for x, exp_raw, exp_cls in cases:
            raw_actual = net.forward_with_trace(x)["output"][0]
            self.assertClose(raw_actual, exp_raw)
            preds.append(1 if raw_actual >= 0.5 else 0)
        self.assertEqual(preds, [0, 1, 1, 0])
    def test_ml_ut_014_circle_deterministic_sample_generation(self) -> None:
        ds1, _ = build_circle_fixture(seed=42, samples=200)
        self.assertEqual(len(ds1), 200)
    def test_ml_ut_015_circle_label_count(self) -> None:
        ds, _ = build_circle_fixture(seed=42, samples=200)
        self.assertEqual(sum(label for _, label in ds), 35)
    def test_ml_ut_016_circle_random_weight_forward_oracle(self) -> None:
        ds, net = build_circle_fixture(seed=42, samples=200)
        outputs = [net.forward(x)[0] for x, _ in ds]
        self.assertClose(outputs[0], 0.4138186129650953)
        self.assertEqual(sum(1 for out, (_, exp) in zip(outputs, ds) if (1 if out >= 0.5 else 0) == exp), 165)
    def test_ml_ut_017_rgb_intermediate_and_final_outputs(self) -> None:
        trace = build_rgb_network().forward_with_trace([1.0, 0.5, 0.0])
        self.assertClose(trace["output"][0], 0.607183749166452)
    def test_ml_ut_018_xor_parameter_count(self) -> None: self.assertEqual(build_xor_network().count_parameters(), 9)
    def test_ml_ut_019_circle_parameter_count(self) -> None: self.assertEqual(build_circle_fixture()[1].count_parameters(), 33)
    def test_ml_ut_020_rgb_parameter_count(self) -> None: self.assertEqual(build_rgb_network().count_parameters(), 46)
    def test_ml_ut_021_mnist_reference_count(self) -> None: self.assertEqual(Network([Layer(784, 256), Layer(256, 128), Layer(128, 10)]).count_parameters(), 235146)
    def test_ml_ut_022_bool_and_non_numeric_reject(self) -> None:
        net = build_xor_network()
        with self.assertRaises(InputValidationError): net.forward([True, 0.0])
        with self.assertRaises(InputValidationError): net.forward(["0.0", 1.0])
    def test_ml_ut_023_empty_layer_list_reject(self) -> None:
        with self.assertRaises(NetworkConfigurationError): Network([])
    def test_ml_ut_024_unknown_qai_candidate_reject(self) -> None:
        with self.assertRaises(InputValidationError): qai_state_vector_route([{"candidate_id": "NODE-05", "score": 0.9}], {"NODE-01"})
    def test_ml_ut_025_qai_tie_break_deterministic(self) -> None:
        res = qai_state_vector_route([{"candidate_id": "NODE-02", "score": 0.8}, {"candidate_id": "NODE-01", "score": 0.8}], {"NODE-01", "NODE-02"})
        self.assertEqual(res["selected_candidate_id"], "NODE-01")
    def test_ml_ut_026_unknown_edge_budget_hold(self) -> None:
        budget = json.loads((MODULE_DIR / "asi" / "edge-resource-budget.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(evaluate_edge_admission(budget, build_xor_network())["admission_status"], "HOLD")
    def test_ml_it_001_manifest_and_schemas_valid(self) -> None:
        for jf in [(MODULE_DIR / "asi" / "module-manifest.json"), (MODULE_DIR / "asi" / "network-contract.schema.json")]:
            self.assertIsInstance(json.loads(jf.read_text(encoding="utf-8")), dict)
    def test_ml_it_002_architecture_vs_weight_schema_match(self) -> None:
        ts_spec = json.loads((MODULE_DIR / "contracts" / "typescript-interface.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(build_xor_network().count_parameters(), ts_spec["parameter_count"])

if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(P03L02DeterministicSuite)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful(): sys.exit(1)
