# Phase 02 - Lesson 06: K-Nearest Neighbors (KNN) and Distances

## 1. Pengantar
KNN adalah algoritma *lazy learning* yang menyimpan seluruh data latih dan menghitung jarak saat prediksi.

## 2. Metrik Jarak
- L1 (Manhattan), L2 (Euclidean), Cosine, Minkowski.

## 3. Konsep Lazy vs Eager
KNN menunda komputasi hingga saat prediksi (lazy), berbeda dengan model seperti SVM atau Decision Tree yang *eager*.

## 4. Bias-Variance pada K
K kecil -> high variance (overfitting). K besar -> high bias (underfitting).

## 5. Scaling
Fitur harus distandardisasi (mean=0, std=1) agar fitur dengan skala besar tidak mendominasi jarak.

## 6. Weighted KNN
Memberikan bobot 1/(d+eps) pada tetangga, sehingga tetangga yang lebih dekat memberi pengaruh lebih besar.

## 7. Tie-Breaking & Duplikat
Deterministik: max suara, lalu jarak terdekat, lalu indeks terkecil. Titik jarak nol (duplikat) hanya menggunakan tetangga jarak nol.

## 8. Curse of Dimensionality
Di dimensi tinggi, rasio jarak terjauh dan terdekat mendekati 1, sehingga KNN kehilangan makna.

## 9. KD-Tree
Struktur data pohon untuk mempercepat pencarian tetangga terdekat dengan mempartisi ruang (O(log N) rata-rata, O(N) worst-case).

## 10. Ball Tree & ANN
Alternatif untuk dimensi tinggi (menghindari curse of dimensionality).

## 11. Kompleksitas
- Train: O(1)
- Predict: O(N*D) brute-force, O(log N) KD-Tree (average).

## 12. Ekstrapolasi Regresi
KNN regresi tidak dapat memprediksi di luar jangkauan data latih (piecewise constant).

## Latihan (E1-E5)
E1: Hitung L2 distance secara manual.
E2: Klasifikasi dengan weighted KNN.
E3: Bandingkan K=1 vs K=5.
E4: KD-Tree traversal.
E5: Eksperimen curse of dimensionality.

## Cara Run
`python -m unittest discover -s tests -v`

## Batas Epistemik
KNN adalah fondasi komputasi berbasis jarak (memori, retrieval, RAG), BUKAN bukti kesadaran atau ASI.