# Phase 01 Lesson 13: Numerical Stability
## Core Topics
- IEEE 754 float32/float16/bfloat16.
- Catastrophic cancellation.
- Stable softmax & cross-entropy.
- Centered finite differences.
- Low-precision simulation.
- Welford variance.
## MICO-JDEQ Correlation
Gate probabilities must be >= 0.85. Unstable softmax causes NaN, violating this gate.
## Julia Conflict Note
No Julia files included per allowlist constraints (`SOURCE_SCOPE_CONFLICT_JULIA_OUTSIDE_ALLOWLIST`).
