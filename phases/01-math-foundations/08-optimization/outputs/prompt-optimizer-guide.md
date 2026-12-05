# OPTIMIZER SELECTION GUIDE

Document ID: MJD-TC-20261206-AG07-PHASE01-LESSON08-OPTIMIZATION-098
Status: COMPLETED_PENDING_REVIEW

## 1. Purpose
Use this prompt to evaluate an optimization problem and select a candidate optimizer and learning-rate schedule. The guide must not claim that one optimizer is universally superior.

## 2. Required problem profile
- Objective or loss function.
- Number of trainable parameters.
- Dataset size.
- Batch strategy: full-batch, stochastic, or mini-batch.
- Gradient source and whether gradients are noisy.
- Initial learning rate.
- Numerical stability requirements.
- Compute and memory constraints.
- Evaluation metric.
- Required reproducibility level.

Unknown inputs must remain UNKNOWN. Do not invent dataset size, gradient statistics, hardware capacity, or convergence evidence.

## 3. Optimizer candidates

### Gradient Descent
Use as a baseline when: objective and gradient are deterministic, simple reference implementation is required, parameter count and evaluation cost are manageable. Risk: fixed learning rate may be too small or too large.

### Gradient Descent with Momentum
Consider when: consecutive gradients point in similar directions, optimization path oscillates in narrow valleys, history-dependent update is useful. Momentum does NOT automatically make a full-batch gradient stochastic — stochasticity depends on the gradient sampling process.

### Adam
Consider when: parameters have gradients with different magnitudes, objective uses noisy or sparse gradients, adaptive per-parameter update is useful. Adam is NOT guaranteed to produce the lowest final validation loss or fastest convergence on every problem. Defaults: lr=0.001, beta1=0.9, beta2=0.999, epsilon=1e-8.

## 4. Learning-rate schedules
- Step Decay: controlled reduction at fixed intervals.
- Exponential Decay: lr = initial_lr * decay_rate**step.
- Cosine Annealing: cosine-shaped decay from initial to minimum rate.
- Warmup + Cosine: linear warmup then cosine decay.

Schedule selection must include initial learning rate, minimum learning rate, total steps, warmup steps if applicable, step indexing convention, and boundary tests.

## 5. Benchmark protocol
1. Same objective function.
2. Same starting parameter vector.
3. Same stopping budget.
4. Same loss metric.
5. Record gradient evaluations.
6. Record divergence and numerical errors.
7. Record schedule and optimizer config.
8. For stochastic runs, record RNG seed and sampling policy.

## 6. Convexity and saddle points
A convex objective has no suboptimal local minimum, but convergence still depends on objective assumptions, gradient information, and learning-rate conditions. A non-convex objective can contain local minima, saddle points, and flat regions. Noise from mini-batches can help exploration in some settings — it does NOT guarantee escape from every saddle point. At an exact stationary point with zero gradient, a deterministic first-order optimizer may remain stationary.

## 7. Decision output
Return a structured recommendation containing: problem profile, known facts, unknown inputs, candidate optimizer, candidate learning-rate schedule, main numerical risks, benchmark protocol, acceptance thresholds, evidence needed before claiming convergence.

Never claim Adam is always fastest. Never claim flat minima always generalize better. Never treat a deterministic full-gradient experiment as SGD noise.