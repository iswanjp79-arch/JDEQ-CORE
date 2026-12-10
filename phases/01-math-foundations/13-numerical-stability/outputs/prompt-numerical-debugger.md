# Numerical Debugger Prompt
## Purpose
Diagnose numerical instabilities in deep learning computations.
## Steps
1. **Error Type**: NaN, Inf, overflow, underflow, catastrophic cancellation.
2. **Operation**: softmax, log, division, variance.
3. **Values**: Record the input values.
4. **Cause**: Root cause.
5. **Solution**: Apply stable alternatives.
## Example
ERROR: NaN in softmax([1000.0, 1001.0])
FIX: Use max-subtraction.
