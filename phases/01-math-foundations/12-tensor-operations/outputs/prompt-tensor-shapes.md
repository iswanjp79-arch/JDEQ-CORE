# Reusable Prompt: Tensor Shape Diagnosis

## Overview
This prompt is designed to diagnose tensor shape mismatches in deep learning models.

## Decision Table
| Operation | Expected Shape Rules |
|-----------|----------------------|
| `matmul`  | A, B -> Broadcast A, B, if A is (m, k) and B is (n, p), k == n -> (m, p) |
| `broadcast` | Dimensions must be equal or one of them must be 1 |
| `cat`     | All dimensions except the concatenation axis must match |
| `Linear`  | Input (*, in_features) -> Output (*, out_features) |
| `Conv2d`  | Input (N, C, H, W) -> Output (N, C', H', W') |
| `BatchNorm` | Input (N, C, H), W) -> Normalized over N, H, W |
| `softmax` | Input (*, C), Normalized over C |
| `NCHW vs NHWC` | NCHW is typical for PyTorch, NHWC for TensorFlow |

## Quick Fixes
- **Matrix Multiplication**: Transpose or reshape the second matrix to align inner dimensions.
- **Broadcasting**: Use `unsqueeze` to add dimensions of size 1 where needed.