# Analisis Faktor Performa Akademik Siswa - Student Performance Factors

Proyek akhir Pengantar Big Data (Sistem Informasi, UNSIKA), Kelompok 06.
Rilis **tugas-2**: akuisisi, kualitas data, dan Exploratory Data Analysis.

## Sumber data
Student Performance Factors, Kaggle (lainguyn123): https://www.kaggle.com/datasets/lainguyn123/student-performance-factors
Lisensi CC0 1.0 Universal. Atribusi dicantumkan sebagai praktik baik. Checksum SHA-256 ada di `data/raw/acquisition_log.json`.

## Struktur
```
data/raw/        CSV asli (tidak diedit) + acquisition_log.json
data/processed/  student_performance_clean.csv, student_performance_model_ready.csv
src/             01_acquire, 02_profile, 03_clean, 04_eda, 05_data_dictionary, 06_build_report
tables/          tabel profiling, cleaning_log, dan EDA (CSV)
figures/         figur EDA (PNG)
docs/            data_dictionary, cleaning_notes, draft_data_section, revisi_tugas1, milestones/tugas-2/
```

## Cara menjalankan
```bash
pip install -r requirements.txt
python src/01_acquire.py
python src/02_profile.py
python src/03_clean.py
python src/04_eda.py
python src/05_data_dictionary.py
python src/06_build_report.py   # opsional: menyusun laporan PDF
```
Semua perubahan terhadap data mentah dilakukan lewat kode; berkas di `data/raw/` tidak boleh diedit manual.
