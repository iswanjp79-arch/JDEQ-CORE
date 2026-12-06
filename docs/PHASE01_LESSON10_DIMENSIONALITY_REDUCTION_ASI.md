# PHASE 01 LESSON 10: DIMENSIONALITY REDUCTION (ASI MAPPING)

## 1. Latent State Compression
Reduksi dimensi bertindak sebagai kompresi *latent state* dalam arsitektur ASI. Data masukan berdimensi tinggi (misalnya sensor time-series atau embedding) diproyeksikan ke ruang fitur berdimensi rendah yang menahan informasi esensial.

## 2. PCA Anomaly Detection
PCA mendeteksi anomali dengan mengevaluasi *reconstruction error*. Data normal berada dalam subspace utama (principal components), sedangkan data anomali menghasilkan error rekonstruksi tinggi.

## 3. Application to MICO-JDEQ
Modul ini diintegrasikan pada Phase 01 Math Foundations untuk mempersiapkan pemrosesan sinyal di Phase 03. Kelas PCA murni (pure Python/TS/Julia) menjamin portabilitas tinggi pada node edge (Z83, HP-Mini) tanpa dependensi ML berat.