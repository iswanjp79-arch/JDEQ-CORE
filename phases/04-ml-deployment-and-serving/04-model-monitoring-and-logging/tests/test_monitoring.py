import unittest
from code.monitoring import ModelMonitor

class TestMonitoring(unittest.TestCase):
    def test_empty(self):
        monitor = ModelMonitor()
        self.assertEqual(monitor.accuracy(), 0.0)

    def test_accuracy(self):
        monitor = ModelMonitor()
        monitor.log(1.0, 1.0)
        monitor.log(0.0, 0.0)
        monitor.log(1.0, 0.0)
        self.assertAlmostEqual(monitor.accuracy(), 2/3, places=4)

if __name__ == '__main__':
    unittest.main()
