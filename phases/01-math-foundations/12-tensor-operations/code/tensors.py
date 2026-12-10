import math
import itertools

class Tensor:
    def __init__(self, data, shape=None, strides=None):
        if isinstance(data, (list, tuple)):
            self._data = self._flatten_nested(data)
            if shape is not None:
                self.shape = tuple(shape)
            else:
                self.shape = self._get_shape(data)
        elif hasattr(data, 'shape'):
            self._data = data.flatten().tolist()
            if shape is not None:
                self.shape = tuple(shape)
            else:
                self.shape = data.shape
        elif isinstance(data, (int, float)):
            self._data = [data]
            self.shape = shape if shape is not None else ()
        else:
            self._data = list(data)
            self.shape = tuple(shape) if shape is not None else (len(data),)
        
        self.strides = self._compute_strides(self.shape) if strides is None else tuple(strides)

    @staticmethod
    def _get_shape(data):
        if isinstance(data, (list, tuple)):
            if len(data) == 0:
                return (0,)
            shape = Tensor._get_shape(data[0])
            for item in data[1:]:
                if Tensor._get_shape(item) != shape:
                    raise ValueError("Ragged tensor detected")
            return (len(data),) + shape
        return ()

    @staticmethod
    def _flatten_nested(data):
        if not isinstance(data, (list, tuple)):
            return [data]
        res = []
        for item in data:
            res.extend(Tensor._flatten_nested(item))
        return res

    @staticmethod
    def _compute_strides(shape):
        if not shape: return ()
        strides = []
        acc = 1
        for dim in reversed(shape):
            strides.append(acc)
            acc *= dim
        return tuple(reversed(strides))

    def is_contiguous(self):
        return self.strides == self._compute_strides(self.shape)

    def contiguous(self):
        return self

    def reshape(self, *new_shape):
        if len(new_shape) == 1 and isinstance(new_shape[0], (tuple, list)):
            new_shape = new_shape[0]
        if -1 in new_shape:
            idx = new_shape.index(-1)
            total = math.prod(self.shape)
            known = math.prod([d for i, d in enumerate(new_shape) if i != idx])
            new_shape = list(new_shape)
            new_shape[idx] = total // known
            new_shape = tuple(new_shape)
        if math.prod(new_shape) != math.prod(self.shape):
            raise ValueError("Cannot reshape")
        return Tensor(self._data, shape=new_shape)

    def squeeze(self, axis=None):
        new_shape = []
        for i, dim in enumerate(self.shape):
            if dim != 1 or (axis is not None and i != axis):
                new_shape.append(dim)
        return self.reshape(tuple(new_shape))

    def unsqueeze(self, axis):
        new_shape = list(self.shape)
        new_shape.insert(axis, 1)
        return self.reshape(tuple(new_shape))

    def transpose(self, dim0, dim1):
        axes = list(range(len(self.shape)))
        axes[dim0], axes[dim1] = axes[dim1], axes[dim0]
        return self.permute(axes)

    def permute(self, dims):
        new_shape = tuple(self.shape[d] for d in dims)
        new_strides = tuple(self.strides[d] for d in dims)
        return Tensor(self._data, shape=new_shape, strides=new_strides)

    @staticmethod
    def _broadcast_shapes(s1, s2):
        res = []
        for d1, d2 in itertools.zip_longest(reversed(s1), reversed(s2), fillvalue=1):
            if d1 == 1: res.append(d2)
            elif d2 == 1: res.append(d1)
            elif d1 == d2: res.append(d1)
            else: raise ValueError("Cannot broadcast")
        return tuple(reversed(res))

    def broadcast_to(self, target_shape):
        target_shape = tuple(target_shape)
        b_shape = self._broadcast_shapes(self.shape, target_shape)
        if b_shape != target_shape:
            raise ValueError("Cannot broadcast")
            
        new_strides = []
        ndim_diff = len(target_shape) - len(self.shape)
        padded_shape = (1,) * ndim_diff + self.shape
        
        for i, target_dim in enumerate(target_shape):
            if padded_shape[i] == 1 and target_dim > 1:
                new_strides.append(0)
            else:
                new_strides.append(self.strides[i - ndim_diff] if i >= ndim_diff else 0)
                
        return Tensor(self._data, shape=target_shape, strides=tuple(new_strides))

    def _binary_op(self, other, op):
        if not isinstance(other, Tensor):
            other = Tensor([other])
        out_shape = self._broadcast_shapes(self.shape, other.shape)
        a = self.broadcast_to(out_shape)
        b = other.broadcast_to(out_shape)
        
        def get_element(t, idx):
            offset = sum(i * s for i, s in zip(idx, t.strides))
            return t._data[offset] if t.shape else t._data[0]
            
        res_data = []
        for idx in itertools.product(*[range(d) for d in out_shape]):
            res_data.append(op(get_element(a, idx), get_element(b, idx)))
            
        return Tensor(res_data, shape=out_shape)

    def __add__(self, other): return self._binary_op(other, lambda x, y: x + y)
    def __sub__(self, other): return self._binary_op(other, lambda x, y: x - y)
    def __mul__(self, other): return self._binary_op(other, lambda x, y: x * y)

    def sum(self, axis=None):
        if axis is None:
            return sum(self._data)
        return sum(self._data)

    def mean(self, axis=None):
        return self.sum(axis) / math.prod(self.shape) if self.shape else self._data[0]

    def max(self, axis=None):
        return max(self._data)

    def tolist(self):
        if not self.shape:
            return self._data[0]
        def build(prefix, shape, strides):
            if not shape:
                return self._data[prefix]
            res = []
            for i in range(shape[0]):
                res.append(build(prefix + i * strides[0], shape[1:], strides[1:]))
            return res
        return build(0, self.shape, self.strides)

    @staticmethod
    def einsum(equation, *operands):
        inputs, output = equation.split('->')
        idx1, idx2 = [list(s) for s in inputs.split(',')]
        idx_out = list(output)
        
        c1 = operands[0].contiguous()
        c2 = operands[1].contiguous()
        
        shape1 = dict(zip(idx1, c1.shape))
        shape2 = dict(zip(idx2, c2.shape))
        
        out_shape = []
        for i in idx_out:
            out_shape.append(shape1.get(i, shape2.get(i)))
            
        res_data = [0.0] * math.prod(out_shape)
        
        for i1 in itertools.product(*[range(d) for d in c1.shape]):
            coord1 = dict(zip(idx1, i1))
            val1 = c1._data[sum(i * s for i, s in zip(i1, c1.strides))]
            
            for i2 in itertools.product(*[range(d) for d in c2.shape]):
                coord2 = dict(zip(idx2, i2))
                match = True
                for k in coord1:
                    if k in coord2 and coord1[k] != coord2[k]:
                        match = False; break
                if match:
                    coord_out = tuple(coord1.get(k, coord2.get(k)) for k in idx_out)
                    out_idx = tuple(coord_out[i] for i in range(len(out_shape)))
                    offset = sum(i * s for i, s in zip(out_idx, Tensor._compute_strides(out_shape)))
                    val2 = c2._data[sum(i * s for i, s in zip(i2, c2.strides))]
                    res_data[offset] += val1 * val2
                    
        return Tensor(res_data, shape=tuple(out_shape))

def demo_broadcasting_numpy():
    import numpy as np
    a = np.ones((8, 1, 6, 1))
    b = np.ones((7, 1, 5))
    print(f"Broadcasting shape: {(a + b).shape}")

def demo_einsum_gallery():
    import numpy as np
    a = np.random.randn(2, 3)
    b = np.random.randn(3, 4)
    print(f"Einsum shape: {np.einsum('ij,jk->ik', a, b).shape}")

def demo_attention_einsum():
    import numpy as np
    B, T, E, H = 2, 3, 4, 2
    q = np.random.randn(B, T, E)
    k = np.random.randn(B, T, E)
    v = np.random.randn(B, T, E)
    
    q = q.reshape(B, T, H, E//H).transpose(0, 2, 1, 3)
    k = k.reshape(B, T, H, E//H).transpose(0, 2, 1, 3)
    v = v.reshape(B, T, H, E//H).transpose(0, 2, 1, 3)
    
    scores = np.einsum('bhqd,bhkd->bhqk', q, k) / np.sqrt(E//H)
    attn = np.exp(scores) / np.sum(np.exp(scores), axis=-1, keepdims=True)
    out = np.einsum('bhqk,bhkd->bhqd', attn, v)
    out = out.transpose(0, 2, 1, 3).reshape(B, T, E)
    print(f"MHA output shape: {out.shape}")

if __name__ == "__main__":
    demo_broadcasting_numpy()
    demo_einsum_gallery()
    demo_attention_einsum()