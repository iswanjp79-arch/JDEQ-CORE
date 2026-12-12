import unittest
from qai.loss_governor import LossHealthGovernor
class TestQAI(unittest.TestCase):
    def test_governor(self):
        gov = LossHealthGovernor()
        self.assertEqual(gov.diagnose()["action_taken"], "NONE")
