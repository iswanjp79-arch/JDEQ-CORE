import unittest
from code.versioning import ModelRegistry

class TestVersioning(unittest.TestCase):
    def test_register_and_rollback(self):
        reg = ModelRegistry()
        reg.register("v1", {"w": 1.0})
        reg.register("v2", {"w": 2.0})
        self.assertEqual(reg.get_active(), {"w": 2.0})
        reg.rollback("v1")
        self.assertEqual(reg.get_active(), {"w": 1.0})

    def test_invalid_rollback(self):
        reg = ModelRegistry()
        with self.assertRaises(ValueError):
            reg.rollback("v99")

if __name__ == '__main__':
    unittest.main()
