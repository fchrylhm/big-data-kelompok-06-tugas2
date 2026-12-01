# Analisis Faktor Performa Akademik Siswa — Student Performance Factors

Proyek akhir **Pengantar Big Data** (Sistem Informasi, Universitas Singaperbangsa Karawang), **Kelompok 06**:
Muhamad Fahri Ilham (2410631250016) dan Ayyubi Wibowo Sentosa (2410631250043).

Satu penelitian yang konsisten dari proposal sampai artikel: faktor apa yang berasosiasi dengan skor ujian siswa, seberapa akurat modelnya,
dan apa risiko bias dan penyalahgunaannya. Artikel final: [`article/`](article/).

## Temuan utama
- Regresi linear mengungguli Random Forest pada data *test* (992 siswa): MAE 0,55 vs 1,06 poin; RMSE 2,54 vs 2,68.
- 50 dari 6.607 skor (0,76%) +15 sampai +30 poin di atas prediksi dan tidak dapat dijelaskan fitur; mereka membuat R² tidak stabil.
- `Attendance` dan `Hours_Studied` mendominasi; dimensi individual ≫ keluarga ≫ sekolah. K-Means tidak menemukan klaster alami.
- Membuang atribut sensitif (`Learning_Disabilities`, `Family_Income`) memperburuk keadilan klasifikasi; Random Forest memprediksi skor siswa rentan terlalu tinggi.
- Data kemungkinan **sintetis**; semua hasil adalah asosiasi, bukan sebab-akibat, dan tidak berlaku untuk populasi siswa tertentu.

## Sumber data
*Student Performance Factors*, Kaggle (lainguyn123): https://www.kaggle.com/datasets/lainguyn123/student-performance-factors — CC0 1.0 Universal.
Atribusi dicantumkan sebagai praktik baik. SHA-256 berkas mentah: `e8df8c4148ef83fb295ca1c092f2c6ee15272c0a8e3018b769a788ab50e96e97` (`data/raw/acquisition_log.json`).

## Struktur
```
data/raw/            CSV asli (tidak diedit) + acquisition_log.json
data/processed/      student_performance_clean.csv, student_performance_model_ready.csv, split_assignment.csv
src/                 01-05 akuisisi/profiling/cleaning/EDA/kamus data (Tugas 2); 07-14 pemodelan, evaluasi, risiko (Tugas 3); 15-18 pembuat dokumen (Tugas 3-4)
tables/ figures/     keluaran analisis (CSV, PNG); tables/t4_uji_reproduksi.csv = hasil uji reproduksibilitas
article/             artikel final: artikel.md (sumber) dan ArtikelFinal_*.pdf
presentation/        Presentasi_Kelompok06.pdf (+ sumber)
docs/                kamus data, catatan cleaning, revisi Tugas 1-2, templates/, milestones/tugas-1 ... tugas-4
run_all.sh           menjalankan seluruh pipeline dari data mentah
requirements*.txt    dependensi (lock = versi yang dipakai untuk hasil di artikel)
LICENSE              MIT untuk kode dan dokumen; dataset tetap CC0
```

## Cara menjalankan (dari lingkungan kosong)
```bash
git clone https://github.com/fchrylhm/big-data-kelompok-06-tugas2.git && cd big-data-kelompok-06-tugas2
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-lock.txt
bash run_all.sh        # ± 5 menit pada 1 inti CPU; tabel, figur, dan (bila ada pandoc + xelatex) PDF dibuat ulang
```
Seluruh eksperimen memakai *seed* 42; semua perubahan terhadap data mentah dilakukan lewat kode (berkas di `data/raw/` tidak boleh diedit manual).
Pembuatan PDF opsional: butuh `pandoc` dan `xelatex` (font DejaVu). Verifikasi hasil: salin repositori ke dua folder, jalankan `run_all.sh` di salah satunya, lalu
`python src/17_check_repro.py <folder_referensi> <folder_jalan_ulang>`.

## Ketersediaan
Data dan kode tersedia di repositori ini. Rilis: `tugas-1`, `tugas-2`, `tugas-3`, `final`.
