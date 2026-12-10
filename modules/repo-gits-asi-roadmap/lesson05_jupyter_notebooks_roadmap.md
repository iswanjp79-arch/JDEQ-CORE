# Roadmap ASI MICO-JDEQ: Jupyter Notebooks (Lesson 05)

## Alur Kerja
1. Eksplorasi -> 2. Eksperimen -> 3. Verifikasi -> 4. Ekstraksi -> 5. Audit -> 6. Penerimaan L0

## Bobot WBS
- Fase 1 (15%): Eksplorasi & Setup
- Fase 2 (25%): Eksperimen & Prototyping
- Fase 3 (20%): Verifikasi & Hygiene
- Fase 4 (25%): Ekstraksi Kode Deterministik
- Fase 5 (15%): Audit & Penerimaan L0
- *Rumus Progres*: Total Progres = Sum(Bobot Fase * Status Penyelesaian)

## Disiplin Kernel & Cell
- `execution_count`: Wajib berurutan.
- Hidden state: Hindari variabel yang didefinisikan di sel yang dilewati.
- Memory hygiene: Hapus variabel besar dengan `del` dan jalankan `gc.collect()`.

## Magic Commands (Khusus IPython/Jupyter)
- `%timeit`, `%%time`, `%matplotlib inline` adalah sintaks khusus lingkungan Jupyter, bukan Python standar. Ekstraksi ke skrip `.py` mengharuskan penghapusan atau penggantian perintah ini.

## Penerapan Teknik Sipil (QTO & RAB)
- Lakukan sanitasi data (pembersihan nilai null/NaN) sebelum melakukan perhitungan Kuantitas (QTO) dan Rencana Anggaran Biaya (RAB).
- Jadwal proyek (Gantt) diekstraksi menjadi fungsi murni.

## Cloud Offload & HITL
- Gunakan Google Colab secara dinamis. Batas waktu (timeout) dan ketersediaan paket adalah kondisi dinamis.
- Human-in-the-loop (HITL) wajib untuk memvalidasi hasil audit sebelum dieksekusi ke produksi.