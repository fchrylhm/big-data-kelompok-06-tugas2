# Catatan eksperimen Tugas 3

| Item | Nilai |
|---|---|
| Versi data | `data/raw/StudentPerformanceFactors.csv`, SHA-256 `e8df8c4148ef83fb295ca1c092f2c6ee15272c0a8e3018b769a788ab50e96e97`; data terolah `student_performance_model_ready.csv` hasil `03_clean.py` |
| Seed | 42 (pembagian data, model, bootstrap, K-Means); 30 seed tambahan (1000-1029) untuk uji kestabilan |
| Pembagian | train 4624 / validation 991 / test 992; stratifikasi desil `Exam_Score`; berkas `data/processed/split_assignment.csv` |
| Fitur | 20 kolom (lihat `src/t3_common.py`: `FEATURES`); dikecualikan: `student_id`, `score_capped`, `Performance_Level`, penanda outlier; `*_was_missing` hanya untuk sensitivitas |
| Target | `Exam_Score` (regresi); `Performance_Level` (klasifikasi; batas 66 dan 69) |
| Validasi silang | RepeatedKFold 5 lipatan x 3 ulangan pada dev (train+validation) |
| Bootstrap | 2000 resampel persentil 95% (regresi); 1000 (klasifikasi) |
| RF regresi | {"max_depth": null, "min_samples_leaf": 2, "max_features": 0.33, "n_estimators_tuning": 200, "n_estimators_final": 500, "dipilih_dari": "RMSE validation terendah"} |
| RF klasifikasi | {"max_depth": null, "min_samples_leaf": 1, "max_features": "sqrt", "dipilih_dari": "macro-F1 validation tertinggi"} |
| Lingkungan | {"python": "3.12.3", "scikit-learn": "1.9.1", "numpy": "2.5.4", "pandas": "3.0.6"} |
| Waktu jalan 08_models.py | 104.3 detik (1 inti CPU) |

## Lima kombinasi RF terbaik di validation (grid 32 kombinasi, 200 pohon)

| max_depth | max_features | min_samples_leaf | RMSE val | MAE val | R² val |
|----------|----------|----------|----------|----------|----------|
| tanpa batas | 0.33 | 2 | 1.95 | 0.9748 | 0.7176 |
| tanpa batas | 0.25 | 2 | 1.9537 | 1.0023 | 0.7166 |
| tanpa batas | 0.33 | 1 | 1.9544 | 0.9889 | 0.7163 |
| tanpa batas | 0.25 | 1 | 1.9665 | 1.0037 | 0.7128 |
| tanpa batas | 0.33 | 5 | 1.9835 | 1.0296 | 0.7078 |

## Keputusan model

1. **Model direkomendasikan:** regresi linear (Huber bila MAE diutamakan). RF kalah pada RMSE (selisih berpasangan 0,150 [0,067; 0,255]), MAE, bias antarkelompok, dan kesederhanaan.
2. **Grid RF diperluas** setelah putaran pertama (optimum di batas grid `max_features` = 0,33 dan `min_samples_leaf` = 1); putaran kedua memberi optimum di bagian dalam. Grid kecil dipilih agar dapat dijalankan ulang cepat; hasil bukan optimum global.
3. **Huber ditambahkan** setelah *error analysis* menemukan 50 baris anomali yang menggeser intersep model kuadrat terkecil.
4. **Definisi 'skor > 75' sebagai ekor** pada analisis awal diganti dengan definisi berbasis residual (> 5 poin) karena skor > 75 juga mencakup siswa dengan prediksi tinggi yang sah.
5. **Anomali tidak dibuang**; hanya dipakai sebagai diagnostik (memakai target, bukan metrik operasional).
6. **`Gender` dipertahankan** walau tidak berkontribusi, agar audit fairness tetap dapat dilakukan; atribut `Learning_Disabilities` dan `Family_Income` tidak boleh dibuang.
7. **Test dipakai sekali** untuk metrik utama; analisis lanjutan (importance, sensitivitas) memakai test yang sama hanya untuk pelaporan, bukan pemilihan model.
