import unittest
from code.pipeline import batch_predict

class TestPipeline(unittest.TestCase):
    def test_batch_predict(self):
        w = [2.0, -1.0]
        b = 1.0
        data = [[1.0, 1.0], [2.0, 3.0]]
        self.assertEqual(batch_predict(w, b, data), [2.0, 2.0])

if __name__ == '__main__':
    unittest.main()
