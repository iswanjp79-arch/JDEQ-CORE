# LINEAR ALGEBRA INTUITION — ENGINEERING SOP

**Document ID:** `MJD-TC-20261205-AG03-PHASE01-L01-LINEAR-ALGEBRA-099`
**Phase:** Phase 01 — Math Foundations
**Lesson:** 01 of 22
**Type:** Learn
**Languages:** Python, Julia
**Duration:** approximately 60 minutes
**Planner status:** `PROPOSAL_PENDING_REVIEW`
**Execution mode:** `PLANNING_ONLY_ZERO_MUTATION`

---

## 1. Purpose and learning outcomes

> Every AI model is matrix math wearing a fancy hat.

This lesson gives learners a geometric and executable understanding of vectors, matrices, dot products, rank, projection, orthonormal bases, QR foundations, eigen-directions and low-rank updates.

## 2. Prerequisites and execution environment

- Python engine target: Python 3.11 or newer, standard library only.
- Julia engine target: Julia 1.9 or newer, standard library only for this teaching implementation.

## 3. Required mathematical invariants

| ID | Invariant | Acceptance |
|---|---|---|
| I1 | Vector and matrix shape contracts | Reject mismatched dimensions |
| I2 | Rank-deficient example | `rank([[1,2],[2,4]]) == 1` |
| I3 | Dependent vectors | Identify and raise unless `drop_dependent=True` |
| I4 | Projection residual | `residual.dot(direction) ~= 0` within tolerance |
| I5 | Modified Gram-Schmidt | Norm deviation and pairwise dot error `<= 1e-9` |
| I6 | Thin QR | Reconstruct `A` within declared tolerance |
| I7 | Symmetric 2x2 eigenpairs | `A v ~= lambda v` within tolerance |
| I8 | Attention scores | Shape `(num_queries, num_keys)`, scale `1/sqrt(d_k)` |
| I9 | LoRA parameter count | Rank-16 factors for 4096x4096 yield 131072 parameters |
| I10 | Cross-language numeric comparison | Explicit tolerance; bitwise equality is not required |

**END OF SOP**
