# Skill: Naive Bayes Chooser (MICO-JDEQ P02L14)

## 1. Kapan Memilih Varian Naive Bayes?
| Varian | Kondisi Data | Contoh Kasus |
|---|---|---|
| **MultinomialNB** | Fitur adalah hitungan (frequencies) atau teks (TF-IDF/Bag-of-Words). | Klasifikasi sentimen, filter spam, kategori berita. |
| **BernoulliNB** | Fitur bersifat biner murni (0 atau 1). Kehadiran lebih penting dari jumlah. | Klasifikasi dokumen pendek, analisis DNA, deteksi kata kunci mutlak. |
| **GaussianNB** | Fitur kontinu dan diasumsikan berdistribusi normal per kelas. | Klasifikasi medis, pengenalan pola, Iris dataset. |

## 2. Batas Epistemik (Penting!)
- **Ranking vs Kalibrasi:** Naive Bayes sering kali sangat baik untuk *ranking* (memilih kelas teratas), tetapi `predict_proba`-nya seringkali **tidak terkalibrasi sempurna** (karena asumsi independensi kondisional yang tidak realistis).
- **Independensi:** Asumsi bahwa semua fitur saling bebas adalah fondasi matematis. Jika fitur sangat berkorelasi, akurasi bisa turun, meski Naive Bayes sering tetap tangguh.

## 3. Laplace Smoothing
- Parameter `alpha` > 0 wajib digunakan. Jika `alpha = 0`, probabilitas fitur yang tidak muncul di data training akan menjadi 0 (yang akan mematikan seluruh prediksi di ruang logaritma).
- `alpha = 1.0` (Laplace) adalah default yang aman. Gunakan sweep `[0.01, 0.1, 1.0, 10.0]` untuk mencari nilai optimal pada data validasi.

## 4. Evaluasi (Gotchas)
- **Zero Variance:** Pada `GaussianNB`, jika varian nol, gunakan `var_smoothing` (default `1e-9`).
- **Log-Space:** Selalu gunakan perhitungan logaritma untuk mencegah *underflow* saat mengalikan banyak probabilitas kecil.
- **Data Leakage:** Pastikan fitur yang dipakai saat `fit` hanya berasal dari data training.

## 5. Checklist Sebelum Deploy
- [ ] Tentukan varian yang tepat (Multinomial/Bernoulli/Gaussian).
- [ ] Cek nilai `alpha` atau `var_smoothing`.
- [ ] Verifikasi tidak ada nilai negatif (Multinomial) atau non-biner (Bernoulli).
- [ ] Cek hasil `predict_proba` (jika butuh probabilitas absolut, kalibrasi dengan Platt scaling atau isotonic regression).