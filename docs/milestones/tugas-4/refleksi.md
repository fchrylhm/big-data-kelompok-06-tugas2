---
title: "Laporan Kontribusi dan Refleksi"
subtitle: "Ayyubi Wibowo Sentosa (2410631250043) — Kelompok 06"
---

## 1. Kontribusi pribadi

| Tugas | Kontribusi saya |
|:-----|:--------------------------------------------------------------|
| 1 | Menyusun Justifikasi Dataset (alasan pemilihan, bias, sensitivitas, izin redistribusi), rencana Metodologi, Tinjauan Pustaka faktor sosial-ekonomi, jadwal kerja, dan draf LICENSE. |
| 2 | Meninjau hasil profiling kualitas data, menyepakati aturan *cleaning* bersama Muhamad Fahri Ilham, dan memeriksa hasil EDA serta revisi Tugas 1. |
| 3 | Merancang protokol evaluasi (split 70/15/15, seed 42, tanpa kebocoran), membangun baseline dan Random Forest, *error analysis*, sensitivitas, *importance*, K-Means, serta penilaian risiko dan *fairness*. |
| 4 | Menyatukan Tugas 1--3 menjadi artikel, menjalankan uji jalan ulang dari direktori kosong, menyusun laporan reproduksibilitas dan presentasi. |

Pembagian dengan rekan satu kelompok: Muhamad Fahri Ilham memegang akuisisi, profiling, *cleaning*, dan EDA (pipeline data); saya melanjutkan ke pemodelan, evaluasi, risiko, dan penulisan akhir. Kami saling meninjau hasil sebelum setiap rilis.

## 2. Refleksi

**Yang paling mengubah cara saya bekerja.** Awalnya saya mengira R² adalah ukuran utama kualitas model. Ternyata untuk model yang sama R² berpindah dari 0,80 (*validation*) ke 0,63 (*test*) hanya karena 10 siswa dengan skor melonjak jatuh ke *test*, padahal MAE-nya stabil di sekitar 0,55 poin. Saya belajar menguraikan galat sebelum menyimpulkan, dan melaporkan interval ketidakpastian, bukan satu angka.

**Model sederhana patut dihormati.** Random Forest yang saya anggap "lebih canggih" kalah dari regresi linear. Itu bukan kegagalan; itu informasi tentang data (hubungannya linear dan aditif, kemungkinan sintetis). Baseline yang kuat menyelamatkan saya dari kesimpulan yang salah.

**Fairness tidak sesederhana membuang kolom sensitif.** Saya semula berasumsi membuang `Learning_Disabilities` dan `Family_Income` akan membuat model lebih adil. Hasilnya sebaliknya: siswa Rendah yang berkesulitan belajar lebih sering terlewat (selisih TPR 0,017 menjadi 0,145). Audit per kelompok lebih jujur daripada "kebutaan" terhadap atribut.

**Reproduksibilitas menemukan bug nyata.** Saat menjalankan pipeline dari direktori kosong, `04_eda.py` gagal karena path relatif yang hanya bekerja dari akar repositori. Masalah seperti ini tidak terlihat oleh penulisnya; karena itu uji oleh orang lain penting.

**Hati-hati dengan sumber.** Draf Tinjauan Pustaka Tugas 1 menyebut beberapa studi tanpa judul; ketika saya menelusurinya, satu studi tidak dapat saya temukan sehingga tidak saya sitasi. Sitasi harus dapat diperiksa.

## 3. Kesulitan dan cara mengatasinya

- *Hasil yang tidak sesuai harapan* (Random Forest kalah; K-Means tidak menemukan klaster): saya melaporkannya apa adanya dan mencari penjelasan melalui uji tambahan (residual, AUC anomali, pembanding data teracak).
- *Kebocoran data*: `Performance_Level` dan `score_capped` diturunkan dari target sehingga dikeluarkan dari fitur; standardisasi dipindah ke dalam *pipeline*.
- *Ruang lingkup yang membengkak*: saya membatasi analisis tambahan pada yang menjawab pertanyaan penelitian atau risiko.

## 4. Yang akan saya lakukan berbeda

Memasukkan uji jalan ulang oleh anggota lain sejak Tugas 2 (bukan di akhir), menyusun daftar pustaka terverifikasi sejak Tugas 1, dan mencari dataset pembanding yang nyata untuk menguji apakah temuan bertahan di luar data yang kemungkinan sintetis.

## 5. Penggunaan alat bantu AI

Saya menggunakan asisten AI (Claude, Anthropic) untuk membantu menyusun kode analisis, dokumen, dan draf naskah. Keputusan analitik, hasil, dan isi akhir saya periksa dan saya pertanggungjawabkan; seluruh angka pada dokumen dihasilkan dari kode di repositori.

## 6. Tautan

Repositori: https://github.com/fchrylhm/big-data-kelompok-06-tugas2 — rilis `final`: https://github.com/fchrylhm/big-data-kelompok-06-tugas2/releases/tag/final
