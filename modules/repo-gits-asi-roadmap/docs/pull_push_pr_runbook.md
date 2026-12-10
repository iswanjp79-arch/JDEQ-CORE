# Runbook: Repo-GITS Pull/Push Controller

## Operational Commands
1. **Status** (Read-only): Memeriksa status repository, branch, HEAD, dan working tree tanpa mutasi.
2. **Fetch** (Local Git mutation): Mengambil perubahan dari `origin` tanpa merge.
3. **Pull** (Local Git mutation): Fast-forward merge (`--ff-only`) dari `@{upstream}`.
4. **SyncFeatureFromMain** (Local Git mutation): Menggabungkan `origin/main` ke `feat/*` setelah simulasi `git merge-tree --write-tree` bersih.
5. **PushPR** (Remote Git mutation): Mendorong `feat/*` ke `origin` dan menghasilkan tautan Compare PR tanpa auto-merge ke `main`.

## Stop Conditions & Recovery Policy
- HOLD jika working tree kotor (kecuali test fixture terisolasi di `$env:TEMP`).
- HOLD jika upstream tidak ditemukan atau bukan berasal dari `origin/`.
- HOLD jika remote URL tidak sesuai dengan `iswanjp79-arch/JDEQ-CORE`.
- DILARANG `git reset --hard`, `git clean`, `git push --force`, atau menghapus branch otomatis.

## Standar MJD-DC-S-03 & Personalisasi Agen v1.0
- **Nomor Kontrol DOLA**: `MJD-DC-S-03` (`MJD-GOV-20261204-074-DOLA-EDITION`)
- **Mode Kerja**: `Buku Kode Etik & Aturan Kerja` (`SYSTEM_ROLE: AG-07_TECHNICAL_EXECUTOR (MICO-JDEQ)`, `AUTHORITY: L0_ISWAN_JUMAN_PANCORO`)
- **Taksonomi 13 Unit**: 9 Macro Blocks + 4 Micro Cognitive Modules; 6 Peran Baku Terkunci; modul domain berstatus `SANDBOXED_DOMAIN_WORKER_UNDER_GATEWAY`.
- **Disiplin Epistemik**: `FACT`, `BY_EVIDENCE_PASTE`, `REPORTED`, `INFERRED`, `UNKNOWN`, `BLOCKED`.

## ASI & Multi-Agent Engineering Correlation Matrix (MJD-LIT-ASI-100)
| Item | Architectural Concept | MICO-JDEQ Implementation |
| --- | --- | --- |
| 1-4 | Recursive Self-Improvement & Discovery Loops | Siklus SPDCCA (`SURVEY -> PREVENT -> DETECT -> CLASSIFY -> CORRECT -> AUDIT`) |
| 5-9 | Deterministic Containment & Institutional AI Governance | Gerbang G0-G4, Zero-Mutation Default, dan isolasi brankas L4 (`04_L4_DATA_VAULT`) |
| 10-13 | Multi-Agent Orchestration & Estafet Pipelines | Estafet berantai `L0 -> JARVIS -> DOLA -> AG-03 -> AG-07 -> AG-04/AG-06 -> L0` |
| 14-16 | Distributed GPU Compute Offload | Komputasi berat cloud bersifat ephemeral dan mengembalikan artefak ber-SHA-256 |
| 17-22 | Advisor vs. Planner Separation | Pemisahan tegas peran Strategic Advisor (`AG-002`), Planner (`AG-03`), dan Executor (`AG-07`) |
| 23-28 | Governed SSOT Long-Term Memory & Mnemonic Sovereignty | `NODE-01 PC-i5` sebagai SSOT tunggal L1-L7 dengan log berantai `CHAIN.jsonl` |
| 29-30 | Multi-Agent Failure Diagnostics & Gateway Traffic Governance | Validasi kontrak sebelum eksekusi serta pelaporan deterministik |
| 31-35 | Agentic PR Concurrency & Merge Conflict Prevention | Isolasi branch `feat/*`, deteksi konflik via `git merge-tree`, dan larangan push langsung ke `main` |
| 36-45 | Action Firewalls, Git Worktree Isolation & Human-Gated Control Planes | Gerbang `$env:MICO_L0_EXECUTION_APPROVED` dan validasi `-ExpectedChangeOrderId` |
| 46-100 | Heterogeneous Edge-Cloud, MCP/A2A, Neuro-Symbolic Audit, World Models, Neuromorphic Edge, Tailscale IaC & SWE Benchmarks | Topologi 5 node heterogen, parser AST PowerShell, validasi JSON/whitespace, serta 17 uji fixture terisolasi |
