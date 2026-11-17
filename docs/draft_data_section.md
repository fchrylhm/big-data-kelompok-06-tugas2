# Draf: Data dan Persiapan Data

## Data
Penelitian ini menggunakan dataset publik *Student Performance Factors* yang diunggah pengguna lainguyn123 di Kaggle dengan lisensi CC0 1.0 Universal. Berkas diakses pada 6 September 2026 dan diverifikasi ulang pada 16 November 2026 menggunakan checksum SHA-256. Dataset berisi 6.607 catatan siswa dengan 20 atribut pada satu waktu (cross-sectional); setiap baris mewakili satu siswa. Sembilan belas atribut berperan sebagai prediktor pada dimensi individual, keluarga, dan sekolah/lingkungan, dengan skor ujian akhir (`Exam_Score`) sebagai target.

Penerbit tidak menjelaskan metode pengumpulan, periode, maupun wilayah asal data. Korelasi antarprediktor yang hampir nol dan sebaran yang mendekati seragam atau normal pada beberapa variabel mengarah pada kemungkinan bahwa data dibangkitkan secara sintetis. Temuan karenanya dibaca sebagai gambaran hubungan pada dataset ini, bukan generalisasi terhadap populasi siswa tertentu.

## Persiapan Data
Persiapan dilakukan lewat skrip yang dapat dijalankan ulang, dengan berkas mentah tidak diubah. Pemeriksaan kualitas mencakup nilai kosong, duplikasi, outlier, distribusi, konsistensi kategori, validitas label, dan skema. Tidak ditemukan duplikat maupun inkonsistensi kategori. Nilai kosong terdapat pada `Teacher_Quality`, `Parental_Education_Level`, dan `Distance_from_Home` (229 baris, 3,47%); karena rata-rata skor kelompok kosong tidak berbeda nyata dari kelompok terisi, nilai tersebut diasumsikan mendekati acak dan diimputasi dengan modus beserta kolom penanda.

Satu skor ujian bernilai 101, melebihi skala 100, sehingga dikoreksi menjadi 100 dan ditandai. Outlier pada jam belajar, sesi bimbingan, dan skor ujian dipertahankan karena masuk akal secara substantif. Variabel ordinal dikodekan menurut urutan alaminya, variabel biner 0/1, dan pengaruh teman sebaya secara one-hot. Kategori kinerja (Rendah, Sedang, Tinggi) dibentuk dari tertil skor ujian untuk pendekatan klasifikasi. Standardisasi ditunda sampai setelah pembagian data latih dan uji untuk mencegah kebocoran informasi.
