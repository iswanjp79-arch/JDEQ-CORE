# ML Pipelines (MICO-JDEQ Phase 02 Lesson 13)

## 1. Tujuan
Membangun pipeline ML deterministik yang mencegah data leakage, melakukan imputasi, scaling, dan encoding secara aman, serta mendukung serialisasi.

## 2. Kontrak Pipeline
- `fit()`: Hanya boleh mempelajari parameter dari data training.
- `transform()`: Menerapkan parameter dari `fit()`.
- `predict()`: Memanggil `transform()` terlebih dahulu sebelum estimator.

## 3. Audit Leakage
- **Clean:** Fit preprocessing hanya pada data train fold, transform pada data test fold.
- **Leaky:** Fit preprocessing pada seluruh data sebelum split. (Dilarang di produksi).

## 4. Eksekusi
`python phases/02-ml-fundamentals/13-ml-pipelines/code/pipeline.py`