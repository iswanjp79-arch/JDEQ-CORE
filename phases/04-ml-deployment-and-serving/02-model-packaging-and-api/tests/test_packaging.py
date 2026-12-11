import unittest
from code.packaging import serialize_model, deserialize_model

class TestPackaging(unittest.TestCase):
    def test_serialize(self):
        self.assertEqual(serialize_model([1.0, 2.0], 0.5), '{"weights": [1.0, 2.0], "bias": 0.5}')

    def test_deserialize(self):
        model = deserialize_model('{"weights": [1.0, 2.0], "bias": 0.5}')
        self.assertEqual(model["weights"], [1.0, 2.0])
        self.assertEqual(model["bias"], 0.5)

    def test_invalid_format(self):
        with self.assertRaises(ValueError):
            deserialize_model('{"invalid": "data"}')

if __name__ == '__main__':
    unittest.main()
