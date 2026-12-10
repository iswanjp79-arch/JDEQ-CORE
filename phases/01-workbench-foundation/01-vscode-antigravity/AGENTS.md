<!-- BEGIN MICO-JDEQ WORKBENCH POLICY -->
# MICO-JDEQ WORKBENCH CONSTITUTION
DOCUMENT_ID: MJD-PLAN-AG03-VSCODE-AGY-L01
TASK_ID: MJD-TC-20261210-AG07-VSCODE-AGY-L01-003

## 1. AUTHORITY
L0 owns final authority. JARVIS (AG-002) is the gateway. DOLA (AG-02) controls policy. AG-03 designs. AG-07 implements. AG-04/AG-06 audit. No self-approval.

## 2. WORKSPACE SCOPE
Root: D:\MICO_STAGING\WORKBENCH_AGY
Forbidden: D:\MICO_SSOT, L4 Vault, NODE-05, L6 Evidence, L7 Governance.

## 3. ZERO-MUTATION DEFAULT
READ_ONLY by default. Identify scope. Inspect before proposing. Request approval for writes. Never use Always Proceed.

## 4. MCP BOUNDARY
Staging-filesystem server is disabled. If activated, it must be read-only and restricted to this root.

## 5. GIT GOVERNANCE
No direct push to main. No force push. No auto-merge. Use feature branches.

## 6. CODE QUALITY
Deterministic, stdlib-first, reject unsupported input. Distinguish FACT from UNKNOWN.

## 7. EVIDENCE CONTRACT
Every report must distinguish FACT, INFERENCE, UNKNOWN. Hash match != semantic correctness.

## 8. STOP CONDITIONS
Stop on: protected path, unknown baseline, invalid config, backup failure.
<!-- END MICO-JDEQ WORKBENCH POLICY -->
