# Skill: Handling Imbalanced Data (P02L17)

Implementasi murni Python Standard Library untuk P02L17.

## Panduan Keputusan Imbalance vs Ukuran Data

| Rasio Imbalance | <1000 baris | 1000-10000 baris | >10000 baris |
|-----------------|-------------|------------------|--------------|
| **<70:30** | Model biasa | Model biasa | Model biasa |
| **70:30..95:5** | Class Weights | Class Weights / SMOTE | Class Weights |
| **>95:5** | SMOTE + Weights | SMOTE + Weights | SMOTE / Undersample ekstrem |

## Threshold Tuning Berbasis Biaya
- Gunakan `bayes_cost_threshold(c_fp, c_fn)` jika biaya False Negative (C_FN) dan False Positive (C_FP) diketahui.
- **Alert Fatigue:** Jika C_FP tinggi (banyak alarm palsu), naikkan threshold evaluasi untuk menekan positif palsu.

## Checklist Pencegahan Data Leakage
1. Lakukan split data (Train/Val/Test) **SEBELUM** melakukan SMOTE/Resampling.
2. Jangan pernah men-tune threshold menggunakan data Test. Gunakan Validation set.
3. Gunakan `stratified_split_indices` untuk memastikan proporsi kelas seimbang di tiap split.