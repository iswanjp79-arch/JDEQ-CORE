# AGENTS.md - MICO-JDEQ Canonical Repository Instructions (Tree-L)

## 1. Authority & 5-Node Topology (L0-L1)
- **Authority (L0):** Iswan Juman Pancoro, ST (`Human Decides, Technology Serves`).
- **5 Physical Nodes:** `NODE-01` PC-i5 (Canonical SSOT, `MAX_PARALLEL_JOBS=1`), `NODE-02` Z83 (Queue/Net), `NODE-03` HP-Mini (Read-Only Monitor), `NODE-05` Infinix X653C (`LOCKED_CLOSED_NO_TOUCH`), `NODE-06` Vivo Y28 (Edge Termux Non-Root).

## 2. Engineering & Tree-L Rules (L3-L7)
- **Python:** Standard library only (`dataclasses`, `datetime`, `bisect`, `json`, `sqlite3`, `hashlib`, `unittest`).
- **PowerShell 7:** Single-block auto-inject, `Set-StrictMode -Version Latest`, `$ErrorActionPreference = 'Stop'`, UTF-8 No BOM, SPDCCA backup before overwrite.
- **Git Governance:** Protected `main`; all changes require an isolated feature branch and Pull Request.

## 3. Verification Commands (L6)
- **Unit Test:** `python -m unittest discover -s <module_dir>/tests -p "test_*.py" -v`
- **SHA-256 Audit:** `Get-FileHash -Algorithm SHA256`

## 4. Operational Tiers (Advisory - Enforced by L0/Gateway/CI)
- **ALWAYS:** Read-only Tree-L audit, local unittest, SHA-256 verification.
- **ASK / HOLD:** File mutations, `git commit`, `git push`, `git merge`.
- **NEVER (Zero-Touch):** Access or scan `03_VAULT_KEYS/`, `04_L4_DATA_VAULT/`, or `NODE-05`; touch `.env`/secrets; run `git push --force`, `git reset --hard`, or `git clean -fd`.
