import importlib.util
import pathlib
import unittest

MODULE_PATH = pathlib.Path(__file__).resolve().parents[1] / "code" / "optimizers.py"
SPEC = importlib.util.spec_from_file_location("lesson08_optimizers", MODULE_PATH)
OPT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(OPT)


class TestRosenbrock(unittest.TestCase):
    def test_minimum(self):
        self.assertAlmostEqual(OPT.rosenbrock([1.0, 1.0]), 0.0, places=9)

    def test_gradient_at_minimum(self):
        for value in OPT.rosenbrock_gradient([1.0, 1.0]):
            self.assertAlmostEqual(value, 0.0, places=9)

    def test_gradient_at_known_point(self):
        actual = OPT.rosenbrock_gradient([-1.0, 1.0])
        self.assertAlmostEqual(actual[0], -4.0, places=9)
        self.assertAlmostEqual(actual[1], 0.0, places=9)


class TestOptimizers(unittest.TestCase):
    def test_gradient_descent_step(self):
        result = OPT.GradientDescent(lr=0.1).step([1.0, -2.0], [0.5, -0.25])
        self.assertAlmostEqual(result[0], 0.95, places=9)
        self.assertAlmostEqual(result[1], -1.975, places=9)

    def test_momentum_accumulates_velocity(self):
        o = OPT.SGDMomentum(lr=0.1, momentum=0.9)
        first = o.step([1.0], [1.0])
        second = o.step(first, [1.0])
        self.assertAlmostEqual(first[0], 0.9, places=9)
        self.assertAlmostEqual(second[0], 0.71, places=9)

    def test_adam_first_update_and_bias_correction(self):
        result = OPT.Adam(lr=0.001).step([1.0, -1.0], [2.0, -3.0])
        self.assertAlmostEqual(result[0], 0.999, places=8)
        self.assertAlmostEqual(result[1], -0.999, places=8)

    def test_optimizer_does_not_mutate_inputs(self):
        params = [1.0, 2.0]
        grads = [0.5, -0.5]
        OPT.GradientDescent().step(params, grads)
        self.assertAlmostEqual(params[0], 1.0, places=9)
        self.assertAlmostEqual(params[1], 2.0, places=9)
        self.assertAlmostEqual(grads[0], 0.5, places=9)
        self.assertAlmostEqual(grads[1], -0.5, places=9)

    def test_dimension_mismatch_rejected(self):
        with self.assertRaises(ValueError):
            OPT.GradientDescent().step([1.0, 2.0], [1.0])

    def test_nan_gradient_rejected(self):
        with self.assertRaises(ValueError):
            OPT.Adam().step([1.0], [float("nan")])

    def test_dimension_change_after_momentum_init_rejected(self):
        o = OPT.SGDMomentum()
        o.step([1.0], [0.5])
        with self.assertRaises(ValueError):
            o.step([1.0, 2.0], [0.5, 0.5])


class TestSchedules(unittest.TestCase):
    def test_step_decay_boundaries(self):
        s = OPT.StepDecay(0.1, step_size=2, gamma=0.5)
        self.assertAlmostEqual(s(0), 0.1, places=9)
        self.assertAlmostEqual(s(1), 0.1, places=9)
        self.assertAlmostEqual(s(2), 0.05, places=9)

    def test_exponential_decay(self):
        s = OPT.ExponentialDecay(0.1, decay_rate=0.5)
        self.assertAlmostEqual(s(2), 0.025, places=9)

    def test_cosine_annealing_boundaries(self):
        s = OPT.CosineAnnealing(0.1, total_steps=10, min_lr=0.01)
        self.assertAlmostEqual(s(0), 0.1, places=9)
        self.assertAlmostEqual(s(10), 0.01, places=9)
        self.assertAlmostEqual(s(100), 0.01, places=9)

    def test_warmup_cosine_boundaries(self):
        s = OPT.WarmupCosineSchedule(0.1, warmup_steps=2, total_steps=6, min_lr=0.01)
        self.assertAlmostEqual(s(0), 0.05, places=9)
        self.assertAlmostEqual(s(1), 0.1, places=9)
        self.assertAlmostEqual(s(2), 0.1, places=9)
        self.assertAlmostEqual(s(6), 0.01, places=9)

    def test_invalid_schedule_step_rejected(self):
        with self.assertRaises(ValueError):
            OPT.ExponentialDecay(0.1, 0.9)(-1)


class TestOptimizeLoop(unittest.TestCase):
    def test_history_has_initial_plus_each_step(self):
        h = OPT.optimize(OPT.GradientDescent(lr=0.0005), OPT.rosenbrock, OPT.rosenbrock_gradient, [-1.0, 1.0], steps=10)
        self.assertEqual(len(h), 11)

    def test_rosenbrock_loss_decreases_with_safe_configuration(self):
        h = OPT.optimize(OPT.GradientDescent(lr=0.0005), OPT.rosenbrock, OPT.rosenbrock_gradient, [-1.0, 1.0], steps=5000)
        self.assertLess(OPT.rosenbrock(h[-1]), OPT.rosenbrock(h[0]))

    def test_invalid_start_dimension_rejected(self):
        with self.assertRaises(ValueError):
            OPT.optimize(OPT.GradientDescent(), OPT.rosenbrock, OPT.rosenbrock_gradient, [1.0], steps=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)