import unittest
import numpy as np
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../phases/01-math-foundations/12-tensor-operations/code')))
from tensors import Tensor

class TestTensor(unittest.TestCase):
    def test_shapes(self):
        t = Tensor([[1, 2], [3, 4]])
        self.assertEqual(t.shape, (2, 2))
        self.assertEqual(t.strides, (2, 1))

    def test_empty_tensor(self):
        t = Tensor([])
        self.assertEqual(t.shape, (0,))
        self.assertEqual(t.tolist(), [])

    def test_ragged_error(self):
        with self.assertRaises(ValueError):
            Tensor([[1, 2], [3]])

    def test_reshape(self):
        t = Tensor([1, 2, 3, 4])
        t2 = t.reshape(2, 2)
        self.assertEqual(t2.shape, (2, 2))
        self.assertEqual(t2.tolist(), [[1, 2], [3, 4]])

    def test_squeeze_unsqueeze(self):
        t = Tensor([[[1], [2]]])
        self.assertEqual(t.shape, (1, 2, 1))
        self.assertEqual(t.squeeze().shape, (2,))
        self.assertEqual(t.unsqueeze(0).shape, (1, 1, 2, 1))

    def test_transpose(self):
        t = Tensor([[1, 2], [3, 4]])
        self.assertEqual(t.transpose(0, 1).tolist(), [[1, 3], [2, 4]])

    def test_broadcasting(self):
        a = Tensor([[1], [2]])
        b = Tensor([1, 2])
        c = a + b
        self.assertEqual(c.tolist(), [[2, 3], [3, 4]])

    def test_einsum(self):
        a = Tensor([[1, 2], [3, 4]])
        b = Tensor([[1, 0], [0, 1]])
        c = Tensor.einsum('ij,jk->ik', a, b)
        self.assertEqual(c.tolist(), [[1, 2], [3, 4]])

    def test_mha_trace(self):
        B, T, E, H = 2, 3, 4, 2
        D = E // H
        q = Tensor(np.random.randn(B, T, E))
        k = Tensor(np.random.randn(B, T, E))
        v = Tensor(np.random.randn(B, T, E))
        
        q = q.reshape(B, T, H, D).transpose(1, 2)
        k = k.reshape(B, T, H, D).transpose(1, 2)
        v = v.reshape(B, T, H, D).transpose(1, 2)
        
        scores = Tensor.einsum('bhqd,bhkd->bhqk', q, k)
        self.assertEqual(scores.shape, (B, H, T, T))
        
        attn = scores
        out = Tensor.einsum('bhqk,bhkd->bhqd', attn, v)
        self.assertEqual(out.shape, (B, H, T, D))
        
        out = out.transpose(1, 2).reshape(B, T, E)
        self.assertEqual(out.shape, (B, T, E))

if __name__ == '__main__':
    unittest.main()