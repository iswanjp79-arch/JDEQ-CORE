import unittest
import os
import sys
import math
import time
import gc
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core.autograd import Value
from core.network import Trainer
from core.trainer import run_xor, run_circle
from qai.chain_logger import ChainLogger
from persistence.sqlite_store import SQLiteStore

class TestBackprop(unittest.TestCase):
    def test_add_grad(self):
        a, b = Value(2.0), Value(3.0)
        c = a + b
        c.backward()
        self.assertEqual(a.grad, 1.0)
        self.assertEqual(b.grad, 1.0)

    def test_mul_grad(self):
        a, b = Value(2.0), Value(3.0)
        c = a * b
        c.backward()
        self.assertEqual(a.grad, 3.0)
        self.assertEqual(b.grad, 2.0)

    def test_shared_node(self):
        a = Value(2.0)
        b = a * a
        c = b + a
        c.backward()
        self.assertAlmostEqual(a.grad, 5.0)

    def test_sigmoid_grad(self):
        a = Value(0.0)
        b = a.sigmoid()
        b.backward()
        self.assertAlmostEqual(a.grad, 0.25)

    def test_nan_rejection(self):
        with self.assertRaises(ValueError):
            Value(float('nan'))
        with self.assertRaises(ValueError):
            Value(float('inf'))

    def test_dimension_mismatch(self):
        from core.autograd import Neuron
        n = Neuron(2)
        with self.assertRaises(ValueError):
            n([1.0, 2.0, 3.0])

    def test_xor_convergence(self):
        res = run_xor()
        self.assertEqual(res, [0, 1, 1, 0])

    def test_circle_training(self):
        self.assertTrue(run_circle())

    def test_chain_logger(self):
        import tempfile
        fd, path = tempfile.mkstemp()
        os.close(fd)
        logger = ChainLogger(path)
        logger.log("TEST", "AG-07", {"msg": "ok"})
        logger.log("TEST", "AG-07", {"msg": "ok2"})
        with open(path) as f:
            lines = f.readlines()
        self.assertEqual(len(lines), 2)
        os.remove(path)

    def test_sqlite(self):
        import tempfile
        fd, path = tempfile.mkstemp()
        os.close(fd)
        try:
            store = SQLiteStore(path)
            store.log_run("run1", {"lr": 0.1}, "OK")
            store.close()
        finally:
            gc.collect()    # Paksa Python membuang objek koneksi
            time.sleep(0.1) # Beri jeda OS Windows melepas file lock
            if os.path.exists(path):
                os.remove(path)

if __name__ == "__main__":
    unittest.main()
