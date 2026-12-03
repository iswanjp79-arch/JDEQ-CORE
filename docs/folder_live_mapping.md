# Folder Live Mapping — JDEQ-CORE

```yaml
DOC_ID: MJD-REPO-001-CORE-FOLDER-MAP
STATUS: BLUEPRINT
MUTATION: PROHIBITED
SCOPE: Pemetaan 10 folder live ke kandidat layer
```

| folder_live | kandidat_layer | status_kanban | alasan |
|---|---|---|---|
| `.devcontainer/` | META | KEEP_IN_PLACE | Konfigurasi dev container; bukan data kanonis. |
| `.github/` | META | KEEP_IN_PLACE | CI, issue template, dan governance repo. |
| `01_PC_i5_KANONIS/` | L1–L7 | KEEP_IN_PLACE | Skeleton kanonis PC-i5; wajib review L0. |
| `08_EVIDENCE/` | L6 | KEEP_IN_PLACE | Evidence/audit; read-only sampai otorisasi. |
| `L6_SYSTEM/` | L6 | KEEP_IN_PLACE | Sistem evidence; bukan L4. |
| `MICO_SYSTEM/` | L5 | KEEP_IN_PLACE | Modul sistem; perlu audit dependency. |
| `agents/agen-zero_legacy/` | L5 | UNKNOWN | Legacy agent; provenance dan dependency belum pasti. |
| `arsenal/` | L5 | KEEP_IN_PLACE | Modul/tool; perlu klasifikasi fungsi. |
| `audit/` | L6 | KEEP_IN_PLACE | Artefak audit; bukan data kanonis. |
| `backups/baseline_v2/` | L6 | KEEP_IN_PLACE | Baseline backup; read-only; bukan SSOT aktif. |