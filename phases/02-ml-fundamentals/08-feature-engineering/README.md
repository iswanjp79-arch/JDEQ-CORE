# Phase 02 - Lesson 08: Feature Engineering & Selection

Implementasi from-scratch **Pure Python** (tanpa library eksternal) untuk Prapemrosesan Data Statistik, Anti-Leakage Encoding, TF-IDF, dan Pipeline Seleksi Fitur.

## 1. Numerical Transforms
Meliputi Min-Max Scaling, Standardization (Z-score), Log Transform, Equal-Width Binning, Polynomial Feature Expansion (urutan cwr), dan Robust Scaling (IQR-based).

## 2. Categorical Encoding & Data Leakage
- One-Hot & Label Encoding (first-appearance).
- Target Encoding (smoothed) & Leave-One-Out Target Encoding.
- Anti-leakage: Pemisahan eksplisit antara `fit` (menghitung statistik) dan `transform` (menerapkan statistik ke data baru/unknown).

## 3. Text Features
Count Vectorizer dan TF-IDF (Term Frequency-Inverse Document Frequency).

## 4. Missing Value Imputation
Imputasi Mean, Median, Mode (dengan perlindungan None), serta penambahan indikator missing value.

## 5. Feature Selection
Variance Thresholding, Korelasi Pearson, Mutual Information (MI), dan Pipeline Filter Selection.

## Latihan
1. K-Means++ (P02L07)
2. Hierarchical/Ward Dendrogram (P02L07)
3. Anomaly Consensus (P02L07)
*(Latihan spesifik P02L08 dapat dilihat pada dokumentasi internal)*

## Cara Menjalankan
`python -m unittest discover -s tests -v`

## Batas Epistemik
Modul ini adalah fondasi prapemrosesan data statistik. **BUKAN** bukti kesadaran atau kecerdasan umum (ASI).