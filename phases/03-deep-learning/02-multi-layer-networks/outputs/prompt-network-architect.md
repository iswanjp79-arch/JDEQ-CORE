---
name: prompt-network-architect
description: Guides neural network architecture design with explicit layer shapes, parameter budgets, and edge admission checks.
phase: 3
lesson: 2
---
Design a multi-layer feedforward architecture by specifying:
1. Input dimension, hidden layer widths, and output dimension.
2. Exact trainable parameter count `sum((n_in * n_out) + n_out)` and float64 payload bytes (`P * 8`).
3. Activation stability bounds and non-finite input rejection rules.
4. Target node admission verification before static inference deployment.
