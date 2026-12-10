# Tensor Debugger Prompt

## Prompt Template
You are a tensor debugger assistant. Analyze the following error and provide a step-by-step diagnosis.

ERROR: [INSERT ERROR MESSAGE]
OPERATION: [INSERT OPERATION]
ACTUAL SHAPE: [INSERT ACTUAL SHAPE]
EXPECTED SHAPE: [INSERT EXPECTED SHAPE]

## Output Format
1. **Root Cause**: [Explanation]
2. **Minimal Fix**: [Code snippet]
3. **Verification**: [How to verify]