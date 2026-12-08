# Phase 02 - Lesson 05: Support Vector Machines (SVM) [R2 - HARDENED]

Implementasi from-scratch **Pure Python** (tanpa library eksternal) dengan validasi input ketat.

## Fitur
1. **Kernel**: Linear, Polynomial, RBF (dibatasi `max_samples=500` untuk mencegah OOM).
2. **Losses**: Hinge Loss, Logistic Loss, Epsilon-Insensitive Loss (SVR).
3. **Helpers**: `convert_labels` ({0,1} ke {-1,1}), `margin_width` (anti norm-0), `find_support_vectors`.
4. **LinearSVM**: Klasifikasi biner (-1, 1) dengan SGD, `decision_function`, `loss_history`.
5. **LinearSVR**: Regresi Support Vector dengan epsilon-tube, `epsilon_loss`, `loss_history`.

## Kompleksitas
- Waktu: O(N * D * n_iters) untuk SGD.
- Ruang: O(N^2) untuk kernel matrix (dibatasi via `max_samples`).

## Keterbatasan & Batas Epistemik
Modul ini adalah fondasi komputasi matematis (optimasi margin, kernel trick), **BUKAN** bukti kesadaran atau kecerdasan umum (ASI). Seluruh klaim validitas tunduk pada unit test aktual.