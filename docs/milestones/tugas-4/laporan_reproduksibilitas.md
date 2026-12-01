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

## 3. Uji B — jalan ulang oleh anggota kedua (**belum dilakukan; wajib diisi**)

Uji A dilakukan oleh penulis kode pada mesin yang sama dengan pengembangan, sehingga belum membuktikan bahwa README cukup bagi orang lain. Tugas 4 mensyaratkan uji oleh anggota yang bukan penulis utama kode. **Muhamad Fahri Ilham** menjalankan satu perintah pada mesin sendiri (Git Bash, Linux, atau macOS; butuh Python 3.10+ dan git):

```bash
curl -O https://raw.githubusercontent.com/fchrylhm/big-data-kelompok-06-tugas2/main/uji_reproduksi_anggota2.sh
bash uji_reproduksi_anggota2.sh
```

Skrip meng-*clone* repositori dua kali (A = referensi, B = salinan uji), membuat lingkungan virtual, memasang `requirements-lock.txt`, menjalankan `run_all.sh` pada B, lalu membandingkannya dengan A, dan menulis berkas `hasil_uji_B.md`. Tempelkan tabel dari berkas itu **menggantikan tabel di bawah** (dan isi dua baris terakhir secara manual bila ada catatan), lalu bangun ulang PDF ini (`python src/18_build_t4_extra.py`) atau cukup unggah tabelnya pada laporan.

| Item | Hasil (diisi penguji) |
|:----------|:------------------------------|
| Tanggal dan penguji | |
| Sistem operasi, Python, jumlah inti CPU | |
| Instalasi `pip install` berhasil? | |
| `bash run_all.sh` selesai tanpa galat? Waktu? | |
| Hasil `17_check_repro.py` (jumlah berkas SAMA / BEDA) | |
| Masalah path, dependensi, atau parameter yang ditemui | |
| Perbaikan yang dilakukan | |

Bila angka berbeda pada perangkat lain, penyebab yang paling mungkin adalah versi pustaka (gunakan `requirements-lock.txt`), jumlah inti CPU pada `n_jobs=-1` (hasil pohon acak tetap deterministik karena `random_state`), atau pembulatan numerik; catat selisih maksimumnya.

## 4. Kesimpulan sementara

Pipeline deterministik pada lingkungan yang sama dan tidak bergantung pada jaringan (data mentah sudah ada di repositori). Dua masalah reproduksibilitas nyata ditemukan dan diperbaiki melalui uji ini (path relatif dan nama berkas non-deterministik). Klaim reproduksibilitas lintas mesin baru dapat dinyatakan setelah Uji B diisi.
