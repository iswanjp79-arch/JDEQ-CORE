# Phase 02 - Lesson 07: Unsupervised Learning

Implementasi from-scratch **Pure Python** (tanpa library eksternal) untuk K-Means, DBSCAN, Spherical GMM, dan Pipeline Anomaly Detection.

## 1. K-Means & Lloyd's Algorithm
K-Means mempartisi data menjadi K cluster dengan meminimalkan inersia (jarak kuadrat ke centroid).

## 2. Inertia & Elbow Method
Inersia mengukur kepadatan cluster. Elbow method mencari titik tekuk pada grafik inersia vs K.

## 3. Silhouette Score
Mengukur seberapa mirip suatu titik dengan clusternya sendiri dibandingkan cluster lain.

## 4. DBSCAN
Kepadatan (density-based) clustering. Mengelompokkan titik yang berdekatan dan menandai titik terisolasi sebagai noise (-1).

## 5. Hierarchical Clustering
(Pembanding) Membangun dendrogram, metode Ward's linkage meminimalkan varians intra-cluster.

## 6. Spherical GMM & EM
Gaussian Mixture Model dengan asumsi matriks kovarians spherical (satu skalar varians per komponen). 
**Keterbatasan:** Elliptical/full covariance tidak diimplementasikan pada versi ini.

## 7. Anomaly Detection Pipeline
Kombinasi DBSCAN (noise points) dan GMM (total mixture density < threshold). Konsensus adalah irisan keduanya.

## Batas Epistemik
Modul ini adalah fondasi statistik untuk clustering dan deteksi anomali. **BUKAN** bukti kesadaran atau kecerdasan umum (ASI).