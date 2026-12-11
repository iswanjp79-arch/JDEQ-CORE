import unittest
from code.ab_testing import ABTestRouter

class TestABTesting(unittest.TestCase):
    def test_routing(self):
        router = ABTestRouter(split_ratio=0.5)
        self.assertEqual(router.route(10), "model_A")
        self.assertEqual(router.route(80), "model_B")

if __name__ == '__main__':
    unittest.main()
