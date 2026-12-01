---
title: "Laporan Singkat Uji Reproduksibilitas"
subtitle: "Kelompok 06 — Pengantar Big Data"
---

## 1. Tujuan dan prosedur

Menguji apakah seluruh hasil (tabel, data terolah, parameter) dapat dihasilkan ulang dari data mentah dan kode pada repositori https://github.com/fchrylhm/big-data-kelompok-06-tugas2, hanya dengan mengikuti README. Prosedur: (1) membuat direktori kosong yang hanya berisi `data/raw/`, `src/`, `docs/templates/`, dan berkas dependensi; (2) menjalankan skrip berurutan (`run_all.sh`); (3) membandingkan seluruh keluaran dengan keluaran referensi memakai `src/17_check_repro.py` (tabel: selisih numerik maksimum < 10⁻⁹; data terolah: SHA-256; parameter: kesamaan isi).

## 2. Uji A — jalan ulang dari direktori kosong (sudah dilakukan)

Penguji: penulis kode Tugas 3 (Ayyubi Wibowo Sentosa), direktori kosong terpisah. Mesin: Linux (sandbox), 1 inti CPU, tanpa akses internet; Python 3.12.3; versi paket sesuai `requirements-lock.txt`.

**Hasil perbandingan.** 53 dari 53 tabel identik; seluruh berkas data terolah, data mentah, dan `params.json` identik; jumlah gambar sama.

| Jenis | Status | Jumlah |
|------------------------------|---------------|---------------|
| data mentah | SAMA | 1 |
| data terolah | SAMA | 3 |
| gambar | SAMA | 1 |
| parameter | SAMA | 1 |
| tabel | SAMA | 53 |

**Waktu jalan** (1 inti CPU): total 255 detik (±5 menit).

| Skrip | Detik |
|---------------------------------------------|---------------|
| 01_acquire | 1 |
| 02_profile | 1 |
| 03_clean | 0 |
| 04_eda | 5 |
| 05_data_dictionary | 1 |
| 07_split | 1 |
| 08_models | 90 |
| 09_error_analysis | 15 |
| 10_importance | 85 |
| 11_sensitivity | 16 |
| 12_clustering | 9 |
| 13_fairness | 25 |
| 14_privacy | 0 |
| 15_build_t3 | 6 |
| TOTAL | 255 |

**Masalah yang ditemukan dan diperbaiki.**

| Masalah | Penyebab | Perbaikan | Status |
|----------------|----------------|----------------|----------|
| 04_eda.py gagal (FileNotFoundError) saat dijalankan dari folder src/ | path relatif 'data/raw/StudentPerformanceFactors.csv' hanya valid jika dijalankan dari akar repositori | memakai config.RAW (path absolut dari lokasi berkas) | selesai |
| Nama berkas confusion matrix berubah tiap eksekusi (pada versi awal 08_models.py) | nama dibentuk dengan hash() Python yang diacak per proses | kamus SLUG tetap | selesai (ditemukan sebelum rilis) |
| Pembuatan PDF gagal: lmodern.sty tidak ada | templat pandoc memuat paket lmodern, tidak terpasang pada TeX Live minimal | stub docs/templates/lmodern.sty; font diatur xelatex (DejaVu) | selesai |
| Tabel gagal dirender (AttributeError 'float' ... 'replace') | pandas 3: astype(str) mempertahankan NaN; nilai 'None' pada max_depth dibaca sebagai NaN | fillna('tanpa batas') pada md_table | selesai |

## 3. Uji B — jalan ulang oleh anggota kedua (sudah dilakukan)

Uji B dilakukan oleh anggota yang bukan penulis utama kode (Muhamad Fahri Ilham) pada mesin sendiri, di folder kosong di luar repositori. Skrip `uji_reproduksi_anggota2.sh` meng-*clone* repositori dua kali dari GitHub (A = referensi, B = salinan uji), membuat lingkungan virtual, memasang `requirements-lock.txt`, menjalankan `run_all.sh` pada B, lalu membandingkannya dengan A memakai `src/17_check_repro.py`.

| Item | Hasil |
|:----------|:------------------------------|
| Tanggal dan penguji | 1 Desember 2026, Muhamad Fahri Ilham |
| Sistem operasi, Python, jumlah inti CPU | Windows (Git Bash, MINGW64), Python 3.14.3, 12 inti |
| Instalasi `pip install` berhasil? | ya |
| `bash run_all.sh` selesai tanpa galat? Waktu? | ya; 309 detik |
| Hasil `17_check_repro.py` (jumlah berkas SAMA / BEDA) | 59 SAMA / 1 BEDA dari 60 berkas |
| Masalah path, dependensi, atau parameter yang ditemui | Tidak ada galat. Satu berkas (`params.json`) berbeda hanya pada versi Python (3.12.3 vs 3.14.3) dan waktu jalan (104,3 vs 61,3 detik). Parameter model dan seed identik. |
| Perbaikan yang dilakukan | Tidak diperlukan. Seluruh tabel dan data terolah identik walau OS, versi Python, dan jumlah inti berbeda. |

Bila angka berbeda pada perangkat lain, penyebab yang paling mungkin adalah versi pustaka (gunakan `requirements-lock.txt`), jumlah inti CPU pada `n_jobs=-1` (hasil pohon acak tetap deterministik karena `random_state`), atau pembulatan numerik.

## 4. Kesimpulan

Pipeline deterministik dan tidak bergantung pada jaringan (data mentah sudah ada di repositori). Dua masalah reproduksibilitas nyata ditemukan dan diperbaiki pada Uji A (path relatif dan nama berkas non-deterministik). Pada Uji B, pipeline dijalankan oleh anggota kedua dari lingkungan kosong di mesin berbeda (Windows, Python 3.14.3, 12 inti) tanpa galat, dan seluruh keluaran numerik identik dengan referensi. Satu-satunya perbedaan ada pada metadata `params.json` (versi Python dan waktu jalan). Dengan demikian, klaim reproduksibilitas lintas mesin dapat dinyatakan untuk repositori ini.