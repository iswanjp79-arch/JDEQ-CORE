<!-- BEGIN MICO-JDEQ WORKBENCH POLICY -->
# MICO-JDEQ — ANTIGRAVITY WORKBENCH CONSTITUTION
DOCUMENT_ID: MJD-PLAN-AG03-VSCODE-AGY-L01
OWNER: L0_ISWAN_JUMAN_PANCORO_ST
NODE: NODE-01_PC-i5

## 1. AUTHORITY
- L0 owns final authority and all acceptance decisions.
- JARVIS AG-002 is the gateway. DOLA AG-02 controls policy.
- AG-03 designs. AG-07 implements. AG-04/06 audit.
- An agent must never self-approve its own work.

## 2. WORKSPACE SCOPE
Authorized Root: D:\MICO_STAGING\WORKBENCH_AGY
Forbidden: D:\MICO_SSOT, 03_VAULT_KEYS, 04_L4_DATA_VAULT, NODE-05.

## 3. ZERO-MUTATION DEFAULT
Default is READ_ONLY. Identify scope. Request approval for writes. Never use Always Proceed as a substitute for approval.

## 4. MCP BOUNDARY
Staging-filesystem server is disabled by default. If activated, must be read-only and restricted.

## 5. GIT GOVERNANCE
No direct push to main. No auto-merge. Use feature branches. Do not expose credentials.

## 6. CODE QUALITY
Deterministic, standard-library-first. Tests must verify behavior, not just code execution.

## 7. EVIDENCE CONTRACT
Distinguish FACT, INFERENCE, UNKNOWN. Hash match != semantic correctness.

## 8. REVIEW AND RECOVERY
Keep pending diffs open. Do not accept automatically. Back up target files. Rollback must not overwrite concurrent changes.

## 9. STOP CONDITIONS
Stop on: protected path, unknown baseline, invalid config, backup failure, concurrent modification.
Final status cannot exceed COMPLETED_PENDING_REVIEW.
<!-- END MICO-JDEQ WORKBENCH POLICY -->