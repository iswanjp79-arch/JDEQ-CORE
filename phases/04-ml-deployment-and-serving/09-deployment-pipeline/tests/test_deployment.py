import unittest
from code.deployment import deployment_status

class TestDeployment(unittest.TestCase):
    def test_success(self):
        self.assertEqual(deployment_status("v1", "v1", True), "SUCCESS")

    def test_rollback(self):
        self.assertEqual(deployment_status("v1", "v2", False), "ROLLBACK")

    def test_progress(self):
        self.assertEqual(deployment_status("v1", "v2", True), "IN_PROGRESS")

if __name__ == '__main__':
    unittest.main()
