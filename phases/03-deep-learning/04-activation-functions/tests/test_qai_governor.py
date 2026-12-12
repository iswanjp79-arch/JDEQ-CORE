import unittest
from qai.multi_path_activation import evaluate_candidates

class TestQAI(unittest.TestCase):
    def test_ranking(self):
        res = evaluate_candidates()
        self.assertTrue(len(res) > 0)
        self.assertEqual(res[0]["candidate_id"], "QAI-ACT-05")
        self.assertTrue(res[0]["finite"])

if __name__ == '__main__':
    unittest.main()