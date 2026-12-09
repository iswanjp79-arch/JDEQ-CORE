# P02L10 — Bias, Variance & the Learning Curve (ASI_EDITION)

- **DOC_ID:** MJD-ARCH-20261209-AG03-P02L10-BIASVARIANCE-ASI-001
- **TASK_ID:** MJD-TC-20261209-AG07-P02L10-BIASVARIANCE-IMPLEMENT-001 (REV 3.0)
- **OTORITAS:** L0 — Iswan Juman Pancoro, ST (Queue Waiver over P02L09 Granted)
- **STATUS:** COMPLETED_PENDING_REVIEW

## Batas Epistemik Wajib
Modul ini adalah fondasi statistik dan diagnostik model; **BUKAN** bukti kesadaran, kecerdasan super, atau tercapainya ASI. Label `ASI_EDITION` adalah penanda tata kelola dan metadata desain MICO-JDEQ.

## 1. Learning Objectives
1. Menurunkan dekomposisi expected prediction error: `Expected Error = Bias^2 + Variance + Irreducible Noise (sigma^2)`.
2. Mendiagnosis high bias (underfitting) dan high variance (overfitting) dari pola train vs test error.
3. Menjelaskan trade-off bias-variance pada L1 (Lasso), L2 (Ridge), Dropout, dan Early Stopping.
4. Melaksanakan eksperimen empiris kurva kompleksitas, learning curve, regularization sweep, dan bagging.

## 2. Diagnosis & Regularisasi
| Pola Error | Diagnosis | Tindakan Teknis |
|---|---|---|
| Train tinggi, Test tinggi (gap kecil) | High Bias (Underfitting) | Tambah fitur/kompleksitas model, turunkan regularisasi |
| Train rendah, Test tinggi (gap besar) | High Variance (Overfitting) | Tambah data, naikkan regularisasi, bagging, sederhanakan model |
| Train rendah, Test rendah (gap kecil) | Good Fit | Pertahankan & pantau generalisasi |
| Train turun, Test mulai naik | Overfitting in progress | Terapkan Early Stopping |

- **Double Descent:** Underparameterized (`p << n`) mengikuti kurva U klasik; Interpolation Threshold (`p ~ n`) memicu puncak varians; Overparameterized (`p >> n`) dapat menurunkan test error kembali melalui implicit regularization.

## 3. Lima Latihan Adaptasi (EX01–EX05)
1. **EX01 (Zero Noise):** Jalankan `noise_std=0.0` dan verifikasi komponen `noise == 0.0`.
2. **EX02 (Data 30 -> 300):** Jalankan `demo_learning_curves()` untuk mengamati penyusutan gap varians.
3. **EX03 (Ridge Lambda Sweep):** Jalankan `demo_regularization_sweep()` pada `degree=15` untuk melihat pertukaran `bias_sq` vs `variance`.
4. **EX04 (Perubahan Fungsi Target):** Bandingkan perilaku kompleksitas pada fungsi periodik murni vs fungsi tren.
5. **EX05 (Bagging 10 Model):** Bandingkan `bagging_predict()` vs estimator tunggal untuk memverifikasi penurunan varians tanpa menggantikan P02L11.

## 4. Menjalankan Pengujian
Jalankan perintah berikut dari root repository `D:\MICO_SSOT\JDEQ-CORE`:

    python -m unittest discover -s phases/02-ml-fundamentals/10-bias-variance/tests -v

## 5. Padanan MICO-JDEQ (ANALOGI PEDAGOGIS)
Semua padanan di bawah ini bersifat **ANALOGI PEDAGOGIS** dan bukan persamaan matematis langsung:
- **Bias:** `DESIGN != ACTUAL STATE` — asumsi desain yang meleset secara sistematis.
- **Variance:** `HEALTH != CONFIDENCE` — hasil yang berubah tajam antar-subset tidak membuktikan ketahanan sistem.
- **Irreducible Noise:** Lantai epistemik — ketidakpastian intrinsik yang tidak bisa dihapus oleh kompleksitas model.
- **Regularization:** L5 Policy Lock — pembatasan ruang gerak agar sistem tidak mengejar noise.
- **Bagging:** Agregasi multi-estimator untuk meredam fluktuasi output (bukan mesh otoritas).