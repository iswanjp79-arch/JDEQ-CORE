# Skill: Original Pure-Python Autograd Engine

This skill documents the original pure-Python autograd engine built in Lesson 05.

## Value Engine (Reverse-Mode)
- The `Value` class wraps a scalar, records its parents (`_prev`), the operation (`_op`), and a local backward function (`_backward`).
- Arithmetic and activation functions (`__add__`, `__mul__`, `__pow__`, `tanh`, `relu`, etc.) accumulate gradients locally using `+=` to correctly handle shared nodes (a value used multiple times in the graph).
- The `backward()` method builds a topological sort of the graph via DFS and iterates in reverse, applying the chain rule.

## Forward Mode vs Reverse Mode
- **Reverse Mode** is implemented in `Value`. It requires one backward pass per output.
- **Forward Mode** is implemented in `Dual`. It propagates derivatives alongside values during the forward pass. It is more efficient for functions with many outputs and few inputs.

## Topological Sort Invariant
Gradient propagation must follow reverse topological order. A node's gradient is only finalized and passed to its children after all paths from the output to that node have been accumulated.

## Gradient Accumulation
When a node is used in multiple operations, its gradient is the sum of contributions from all paths. The `_backward` closures use `+=` to enforce this invariant.

## Finite-Difference Gradient Checking
Numerical gradients are computed using central differences: (f(x+h) - f(x-h)) / 2h. The `gradient_check` function compares this against the autodiff gradient. The difference should be < 1e-5.

## XOR MLP
The `Neuron`, `Layer`, and `MLP` classes use `Value` objects for weights and biases. The network is trained on XOR using MSE loss and gradient descent. The deterministic seed ensures reproducible convergence.

## WBS/REPO/GITS Traceability
- **WBS**: Phase A (Value), Phase B (Ops), Phase C (MLP), Phase D (Gradient Check), Phase E (Evidence).
- **REPO**: P1 (Identity), P2 (Lineage from `origin/main`), P3 (Semantic), P4 (Succession).
- **GITS**: G1 (Identity), G2 (Integrity), G3 (Governance), G4 (Recovery).
