# JDEQ-CORE

```yaml
DOC_ID: MJD-REPO-001-CORE
STATUS: ACTIVE_GOVERNED_CONSOLIDATION (main 4404a9a; security redacted, awaiting AG-04 closure)
NODE_COUNT: 5
MUTATION: PROHIBITED
OWNER: L0
SCOPE: Konstitusi Sistem, Canonical Map, SOP, Approval Gate, dan Schema L7
AUTHORITY: L0 Iswan Juman Pancoro, ST (EAETERNA R' One)
GOVERNANCE: DOLA (AG-02)
GATEWAY: JARVIS (AG-002)
PLANNER: ChatGPT (AG-03)
EXECUTOR: DeepSeek (AG-07)
AUDITOR: Claude (AG-04) + Mistral
```

## 1. Invariant Inti

* `REPO != NODE`. Lima node fisik tetap: PC-i5, Z83, HP-Mini, Vivo Y28, Infinix X653C.
* PC-i5 adalah satu-satunya **SSOT** dan **Orchestrator**.
* GitHub hanya menyimpan **kontrak, manifest, SOP, schema, evidence, dan Kanban** — bukan data kanonis.
* Edge Node dilarang memiliki `04_L4_DATA_VAULT/`, `06_L6_EVIDENCE_AUDIT/`, `07_L7_GOVERNANCE/`.
* Semua perubahan melalui **Pull Request**; `main` dilindungi.
* **Zero secret** di repo: token/API key/credential/email/IP dilarang masuk commit history.

## 2. Peta 10 Repo Kontrak

| No | Repo | Layer | Owner | Status |
|---|---|---|---|---|
| 1 | `JDEQ-CORE` | L7 + schema | PC-i5 / L0 | **ACTIVE_STEP_1** |
| 2 | `JDEQ-SSOT-MANIFEST` | L4 manifest (metadata only) | PC-i5 | QUEUED_AFTER_01 |
| 3 | `JDEQ-PC-I5-KANONIS` | L1–L7 skeleton | PC-i5 | QUEUED_STEP_2 |
| 4 | `JDEQ-EDGE-Z83` | L1,L2,L3,L5 | Z83 | DEFERRED_EDGE |
| 5 | `JDEQ-EDGE-HP-MINI` | L1,L2,L3,L5 | HP-Mini | DEFERRED_EDGE |
| 6 | `JDEQ-EDGE-VIVO-Y28` | L1,L2,L3,L5 (L4/L6/L7 lama = review only) | Vivo Y28 | DEFERRED_EDGE |
| 7 | `JDEQ-EDGE-INFINIX-X653C` | L1,L2,L3,L5 | Infinix | **LOCKED_CLOSED_NO_TOUCH** |
| 8 | `JDEQ-KANBAN-FRACTAL` | Cross-node Kanban | AG-02 / AG-03 | QUEUED_STEP_3 |
| 9 | `JDEQ-EVIDENCE-AUDIT` | L6 hash & audit | AG-04 / PC-i5 | QUEUED_AFTER_08 |
| 10 | `JDEQ-MIGRATION-D` | Migration SOP & dry-run | AG-07 | QUEUED_STEP_4 |

> **Catatan Kritis:** `JDEQ-EDGE-INFINIX-X653C` berstatus `LOCKED_CLOSED_NO_TOUCH`. Repo #7 tidak boleh dibuat, disentuh, atau dimutasi sampai ada otorisasi tertulis terpisah dari L0.

## 3. Struktur Folder Repo #1 (JDEQ-CORE)

> **PROPOSED_BLUEPRINT — BUKAN pohon live.** Pohon ini adalah usulan blueprint, bukan representasi isi repo live. Repo live memiliki 48 folder root (dihitung dari scan) yang dilindungi ZERO-MUTATION dan dipetakan di `docs/folder_live_mapping.md`.

```text
JDEQ-CORE/
├── README.md
├── docs/
│   └── folder_live_mapping.md
├── schemas/
│   ├── node_contract.schema.json
│   └── kanban_card.schema.json
├── manifests/
│   └── local_node_manifest.TEMPLATE.md
├── kanban/
├── 01_L1_PHYSICAL/
├── 02_L2_HOST_CONNECTIVITY/
├── 03_L3_KERNEL_RUNTIME/
├── 04_L4_DATA_VAULT/
├── 05_L5_CODE_MODULES/
├── 06_L6_EVIDENCE_AUDIT/
└── 07_L7_GOVERNANCE/
    └── REPO_INITIALIZATION_SOP.md
```

## 4. Status

`AUDIT_AG04_SELESAI_PENDING_L0` - laporan: phases/00-foundation/gate04-audit/GATE04_AUDIT_REPORT.md. Status naik hanya setelah ratifikasi L0.