# Runbook: Repo-GITS Pull/Push Controller

## Overview
Script inisi menjadi kontroller unggul untuk operasi Git dalam ekosistem MICO-JDEQ. Dirancang untuk mencegah mutasi mandual dan memastikan semua operasi pull/push/sync memenahi aturan governance.

## Commands
1. **Status**: Read-only. Memberikan informasi repository, branch, HEAD, dan status working tree.
2. **Fetch**: Mengambil perubahan dari origin tanpa merge.
3. **Pull**: Mengambil perubahan dan melakukan fast-forward merge (jika mungkn).
4. **SyncFeatureFromMain**: Menggabungkan main ke feature branch secara aman.
5. **PushPR**: Mendoring feature branch ke origin untuk keview PR.

## Executor Code of Ethics & Working Rules (AG-07)
- Tidak melakukan push langsung ke main.
- Sema, operasi mutasi harus memiliki otorisasi L0 dan Change Order.
- Tidak menghapus atau mengubah buti historis Git.
- Menjaga protokol Zero-Trust dan purifikasi bukti audit.