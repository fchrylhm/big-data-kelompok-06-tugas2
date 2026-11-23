---
title: "Analisis Faktor Performa Akademik Siswa"
subtitle: "Regresi, klasifikasi, dan penilaian risiko pada Student Performance Factors"
author: "Muhamad Fahri Ilham · Ayyubi Wibowo Sentosa — Kelompok 06"
date: "Pengantar Big Data · Sistem Informasi · UNSIKA · 2026"
---

## Masalah dan pertanyaan penelitian

- Sekolah sulit menentukan **faktor mana** yang benar-benar berasosiasi dengan skor ujian
- Metrik agregat (R²) dan model "pintar" dapat menyesatkan; model penanda siswa berisiko bias
- **RQ1** faktor terkuat? **RQ2** sosial-ekonomi vs individual? **RQ3** seberapa akurat regresi? **RQ4** ada kelompok siswa bermakna?
- Tambahan: risiko privasi, bias, dan penyalahgunaan

## Data

- *Student Performance Factors* (Kaggle, CC0): **6.607 siswa**, 19 prediktor + `Exam_Score`
- Dimensi: individual (10), keluarga (5), sekolah (4); *cross-sectional*
- Kualitas: 229 baris kosong (3,47%), 0 duplikat, 1 skor 101 → dibatasi 100
- Korelasi antarprediktor ≈ 0 → **indikasi data sintetis** → hasil = asosiasi pada dataset ini

## Rancangan evaluasi

- Split **70/15/15**, stratifikasi, seed 42; tuning hanya di *validation*; *test* dipakai sekali
- Baseline: rata-rata, **regresi linear**; lanjutan: **Random Forest**; tambahan: Huber, logistik
- Metrik: MAE, RMSE, R² + CI *bootstrap*; validasi silang 5×3; 30 seed
- Tanpa kebocoran: `Performance_Level`, `score_capped` bukan fitur; standardisasi di dalam *pipeline*

## Hasil 1 — linear mengalahkan Random Forest

| Model | RMSE | MAE | R² |
|------------------------------|----------|----------|----------|
| Rata-rata | 4,18 | 2,92 | -0,00 |
| Regresi linear | 2,54 | 0,55 | 0,63 |
| Huber | 2,54 | 0,51 | 0,63 |
| Random Forest | 2,68 | 1,06 | 0,59 |

- Selisih RMSE berpasangan (RF − linear): **+0,15** [0,07; 0,26]
- Hubungan fitur–skor hampir **linear dan aditif**

## Hasil 2 — dua populasi dalam satu target

![](figures/fig14_residual_diagnostik.png){height=62%}

- **50 siswa (0,76%)** skornya +15 s.d. +30 poin di atas prediksi; tidak dapat diprediksi dari fitur (AUC 0,56)
- 98% galat kuadrat *test* berasal dari mereka → R² 0,80 (val) vs 0,63 (test)

## Hasil 3 — faktor dominan

![](figures/fig16_importance_fitur.png){height=58%}

- `Attendance` (+2,29/SD) dan `Hours_Studied` (+1,79/SD) mendominasi
- Individual R² 0,53 ≫ keluarga 0,08 ≫ sekolah 0,010 — **asosiasi, bukan sebab-akibat**

## Klasifikasi dan pengelompokan

- Klasifikasi tiga tingkat: logistik akurasi **0,95**, RF 0,86; kesalahan dua tingkat ≈ 0
- K-Means: *silhouette* 0,062 ≈ data teracak (0,068) → **tidak ada klaster alami**
- Segmen 2×2 (kehadiran × jam belajar) menjelaskan η² = 0,35, jauh lebih berguna

## Risiko: privasi, bias, fairness

![](figures/fig20_fairness.png){height=52%}

- Membuang `Learning_Disabilities` + `Family_Income`: selisih TPR **0,02 → 0,15**
- RF memprediksi skor siswa rentan terlalu tinggi; linear tanpa bias signifikan
- 8 atribut demografis → 136 siswa unik (k = 1)

## Pembahasan dan keterbatasan

- Hasil sejalan arah literatur (kehadiran, SES) tetapi **lebih ekstrem** (kehadiran r = 0,58 vs ρ = 0,44; `Previous_Scores` lemah) → konsisten dengan data sintetis
- Laporkan MAE + CI + banyak seed; uraikan galat sebelum menilai model
- Keterbatasan: data sintetis, tanpa desain kausal, definisi anomali memakai target, satu dataset

## Kesimpulan

1. Faktor terkuat: **kehadiran dan jam belajar**
2. Individual ≫ sosial-ekonomi pada data ini
3. **Regresi linear** paling sesuai (MAE 0,55); R² tidak stabil karena 50 anomali
4. Tidak ada klaster alami
5. Gunakan hanya sebagai **pendukung keputusan manusia**; audit per kelompok

## Demo repositori

`github.com/fchrylhm/big-data-kelompok-06-tugas2`

```
data/raw → src/01..14 → tables, figures → article, presentation
bash run_all.sh   # seluruh pipeline dari data mentah
python src/17_check_repro.py A B   # uji reproduksibilitas
```

- Rilis `tugas-1` · `tugas-2` · `tugas-3` · `final` — 5 menit, seed 42, 53/53 tabel identik pada jalan ulang
