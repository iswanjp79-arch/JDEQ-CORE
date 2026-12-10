# ASI Roadmap & Tree-L PDCCA Toolchain (MICO-JDEQ)

- **DOC_ID:** MJD-ARCH-20261209-AG03-ASI-ROADMAP-001
- **TASK_ID:** MJD-TC-20261209-AG07-ASI-TOOLCHAIN-IMPL-001
- **OTORITAS:** L0 — Iswan Juman Pancoro, ST
- **STATUS:** COMPLETED_PENDING_REVIEW

## Batas Epistemik Wajib
Modul ini adalah fondasi rekayasa sistem (pipeline, bukti hash, tata kelola agen); **BUKAN** pernyataan, bukti, atau janji tercapainya kesadaran mesin atau ASI. Label `ASI_EDITION` adalah penanda tata kelola dan metadata desain MICO-JDEQ.

## WBS ASI Roadmap (5 Fase)
Total bobot = 100%. Tidak boleh diubah tanpa Change Control.
1. **Fase A (Foundation) - 15%**: Kontrak L0, fundamental algoritma, identitas node/agen.
2. **Fase B (Toolchain Core) - 25%**: PowerShell Auto-Inject framework, PDCCA workflow, Tree-L scanner.
3. **Fase C (AI Compute) - 20%**: Capability detection, routing, isolasi data.
4. **Fase D (Integration & Verification) - 25%**: Observability, traceability, integrity verification.
5. **Fase E (Commissioning & Handover) - 15%**: Runbook, backup/restore, monitoring.

## Matriks Progres Berbasis Bukti
- `NOT_STARTED = 0.0`
- `IN_PROGRESS = 0.0` (Aktivitas tidak menaikkan progres)
- `IMPLEMENTED = 0.5` (Artefak fisik tersedia)
- `VERIFIED = 0.8` (Lulus audit independen)
- `ACCEPTED = 0.9` (Diterima L0)
- `COMMISSIONED = 1.0` (Handover selesai)

## REPO 4 Pyramids
1. **P1 Identity**: Task ID, Agent Registry.
2. **P2 Lineage**: Provenance, commit ancestry, SHA-256.
3. **P3 Semantic**: Tree-L hierarchy, dependency graph.
4. **P4 Succession**: Backup, restore plan, recovery manifest.

## GITS 4 Engines
1. **G1 Identity**: Validasi identitas & otoritas (gh auth).
2. **G2 Integrity**: SHA-256, unittest, schema validation.
3. **G3 Governance**: Task Card, DOLA gate, protected branch policy.
4. **G4 Recovery**: PDCCA, backup-first, rollback terkontrol.

## Register Konflik/Unknown
- **C1_VIVO_NODE_ID**: Identitas Vivo Node terkonfirmasi dari log lama, tetap dipantau.
- **UNKNOWN**: Algoritma kanonis binary index heuristic (schema, collision policy) menunggu spesifikasi L0.