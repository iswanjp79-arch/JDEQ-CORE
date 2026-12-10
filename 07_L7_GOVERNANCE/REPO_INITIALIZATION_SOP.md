# REPO_INITIALIZATION_SOP

```yaml
DOC_ID: MJD-REPO-001-CORE-SOP-INIT
STATUS: BLUEPRINT
NODE_COUNT: 5
MUTATION: PROHIBITED
OWNER: L0
SCOPE: Audit-dan-perluas Repo #1 JDEQ-CORE
```

## 1. Prinsip Dasar

* Repo existing: `JDEQ-CORE` — **Public**, **392 commits**, head `dcfl921`.
* **Dilarang** membuat repo private baru. Tindakan yang diizinkan: **audit-dan-perluas** repo existing.
* Perubahan visibilitas repo (public/private) adalah **wewenang tertulis L0** saja.
* Semua perubahan melalui **Pull Request** ke `main`; branch `main` dilindungi.
* **ZERO-MUTATION** aktif untuk 10 folder live di repo.

## 2. ZERO-MUTATION — 10 Folder Live

Folder berikut **dilarang** dihapus, dipindah, di-rename, atau ditimpa tanpa otorisasi tertulis L0:

```text
.devcontainer/
.github/
01_PC_i5_KANONIS/
08_EVIDENCE/
L6_SYSTEM/
MICO_SYSTEM/
agents/agen-zero_legacy/
arsenal/
audit/
backups/baseline_v2/
```

Tindakan yang diizinkan pada tahap ini: **baca, inventarisasi, dokumentasi, dan pemetaan** ke `docs/folder_live_mapping.md`.

## 3. Issue Template = BACKLOG

Lima issue template berikut berstatus **BACKLOG**, bukan berkas yang sudah ada:

| File Rencana | Label | Tujuan |
|---|---|---|
| `.github/ISSUE_TEMPLATE/move.yml` | `MOVE` | Objek dengan target kanonis & dependency terverifikasi |
| `.github/ISSUE_TEMPLATE/keep-in-place.yml` | `KEEP_IN_PLACE` | Objek aktif/protected/tidak bermanfaat dipindah |
| `.github/ISSUE_TEMPLATE/duplicate-quarantine.yml` | `DUPLICATE_QUARANTINE` | Duplikat hash identik, salinan kanonis teridentifikasi |
| `.github/ISSUE_TEMPLATE/conflict.yml` | `CONFLICT` | Target collision / isi berbeda / klaim kanonis ganda |
| `.github/ISSUE_TEMPLATE/unknown.yml` | `UNKNOWN` | Provenance/owner/dependency belum cukup |

## 4. Manifest Node Lokal

* Template manifest disimpan di `manifests/local_node_manifest.TEMPLATE.md`.
* File manifest berisi data lokal dan **LOCAL_ONLY_PC_I5_L4** — **DILARANG PUSH KE GITHUB**.
* Data aktual (hostname, IP Tailscale, email, token) **tidak boleh** masuk repo.
* Placeholder template boleh dipublikasikan; isian nyata tetap lokal di PC-i5.

## 5. Larangan Mutlak

* **Zero secret**: token, API key, credential, password, private key, email akun, dan IP nyata dilarang masuk commit history.
* Dilarang menyimpan data kanonis L4 di repo ini.
* Dilarang membuat repo #2 s.d. #10 pada tahap ini.
* Dilarang menyentuh `NODE-05-INFINIX-X653C` (`LOCKED_CLOSED_NO_TOUCH`).
* Dilarang mengubah data lokal `D:\`, SSOT, atau WSL dari repo ini.

## 6. Kriteria Selesai

* Repo existing diaudit dan diperluas, bukan dibuat ulang.
* 10 folder live tercatat sebagai ZERO-MUTATION.
* 5 issue template tercatat sebagai BACKLOG.
* Manifest lokal-only memiliki peringatan keras.
* Tidak ada secret/email/IP di commit history.
* Menunggu audit GATE_04 (Claude + Mistral) dan penerimaan L0.