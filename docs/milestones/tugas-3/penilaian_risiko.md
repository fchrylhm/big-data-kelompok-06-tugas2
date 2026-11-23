# Penilaian risiko dan keterbatasan (Tugas 3)

### Penilaian privasi, keamanan, bias, fairness, penyalahgunaan, dan residual risk

**Skenario penggunaan yang dinilai.** Model dibayangkan membantu sekolah menandai siswa berkinerja Rendah agar mendapat dukungan tambahan. Kesalahan yang paling merugikan adalah siswa Rendah yang tidak ditandai (*false negative*) dan penggunaan label untuk menyeleksi atau menstigma. Penilaian ini bersifat analitis pada dataset publik; penggunaan pada data sekolah nyata memerlukan penilaian terpisah.

**Fairness.** Regresi logistik dengan seluruh fitur menandai siswa Rendah dengan *recall* ≥ 0,96 pada **setiap** kelompok yang diuji, dan selisih TPR antarkelompok kecil (≤ 0,017; Tabel 9). Laju prediksi "Rendah" berbeda antarkelompok (selisih hingga 0,12), tetapi mengikuti laju aktual masing-masing kelompok; perbedaan ini mencerminkan perbedaan skor pada data, bukan kesalahan model, namun tetap berisiko menstigma bila dipakai untuk menyortir siswa. Dua temuan penting: (1) **membuang atribut sensitif justru memperburuk keadilan** — tanpa `Learning_Disabilities` dan `Family_Income`, selisih TPR membengkak (0,145 untuk disabilitas), artinya siswa Rendah dengan kesulitan belajar lebih sering terlewat; (2) Random Forest memiliki selisih TPR lebih besar dan bias prediksi skor terlalu tinggi pada kelompok rentan (Tabel 10). Hardt dkk. (2016) telah menunjukkan bahwa menghapus atribut sensitif tidak menjamin keadilan karena atribut lain dapat menjadi proksi; temuan di sini menambahkan bahwa penghapusan juga menurunkan *recall* kelompok yang bersangkutan. Pola ini selaras dengan peringatan Baker dan Hawn (2022) bahwa bias algoritmik pada kelompok status sosial-ekonomi dan disabilitas kurang terstudi dan sering tersembunyi di balik metrik agregat.

**Tabel 9.** Kesenjangan antarkelompok pada klasifikasi `Performance_Level` (prediksi *out-of-fold*, 6.607 siswa; selisih maksimum − minimum antarkelompok; CI 95% bootstrap).

| Atribut | Selisih TPR Rendah: logistik semua fitur [CI] | Logistik tanpa Gender, Disabilitas, Pendapatan [CI] | Random Forest [CI] | Selisih laju prediksi Rendah (logistik) |
|---------|-------------|---------------|------------|---------|
| Gender | 0,006 [0,000; 0,016] | 0,002 [0,001; 0,020] | 0,010 [0,001; 0,032] | 0,017 |
| Pendapatan keluarga | 0,009 [0,003; 0,025] | 0,075 [0,059; 0,094] | 0,037 [0,014; 0,064] | 0,098 |
| Kesulitan belajar | 0,017 [0,001; 0,037] | 0,145 [0,104; 0,186] | 0,030 [0,003; 0,065] | 0,116 |
| Akses internet | 0,004 [0,000; 0,024] | 0,016 [0,001; 0,040] | 0,060 [0,018; 0,102] | 0,103 |
| Jarak rumah | 0,011 [0,003; 0,030] | 0,017 [0,005; 0,044] | 0,042 [0,018; 0,077] | 0,115 |

**Tabel 10.** Bias rata-rata regresi per kelompok (aktual − prediksi, poin skor; negatif = diprediksi terlalu tinggi).

| Kelompok | n | Bias regresi linear [CI 95%] | Bias Random Forest [CI 95%] |
|-----------------|-----|------------------|------------------|
| Berkesulitan belajar | 695 | 0,00 [-0,17; 0,21] | -0,62 [-0,79; -0,42] |
| Tanpa akses internet | 499 | -0,00 [-0,18; 0,21] | -0,73 [-0,93; -0,53] |
| Rumah jauh | 658 | 0,05 [-0,12; 0,27] | -0,51 [-0,70; -0,31] |
| Pendapatan rendah | 2672 | 0,01 [-0,05; 0,10] | -0,29 [-0,36; -0,19] |
| Pendapatan tinggi | 1269 | 0,03 [-0,10; 0,18] | 0,38 [0,23; 0,54] |
| Perempuan | 2793 | 0,00 [-0,09; 0,08] | -0,03 [-0,11; 0,06] |
| Laki-laki | 3814 | 0,00 [-0,05; 0,07] | -0,02 [-0,09; 0,06] |

![Kiri: bias regresi per kelompok. Kanan: siswa Rendah yang berhasil ditandai (TPR) per kelompok.](figures/fig20_fairness.png){width=100%}

**Tabel 11.** Register risiko dan risiko residual.

| Area | Risiko | Bukti dari analisis | Mitigasi | Risiko residual |
|------|-----------|----------------|----------------|-------|
| Privasi | Dataset publik (CC0) tanpa nama, alamat, atau ID asli. Namun kombinasi atribut demografis dapat bersifat unik. | Dengan 8 atribut (Gender, School_Type, Family_Income, Parental_Education_Level, Distance_from_Home, Learning_Disabilities, Internet_Access, Extracurricular_Activities) terdapat 136 siswa unik (k = 1) dan 9,6% baris dengan k < 5; dengan 3 atribut dasar k minimum = 151. | Tidak menggabungkan data dengan sumber lain; tidak mempublikasikan data baru di luar CC0 asli; bila diterapkan pada data sekolah nyata, hanya pakai atribut yang diperlukan dan agregasi minimum 10 siswa. | Rendah (data publik); Sedang bila dipakai pada data nyata |
| Keamanan | Repositori publik; integritas data dan lingkungan. | Tidak ada kredensial, token, atau data pribadi di repositori; berkas mentah diverifikasi SHA-256; model tidak disimpan (dibuat ulang dari seed). | Verifikasi checksum pada setiap pengunduhan; versi paket dicatat pada `params.json` dan `requirements.txt`; tidak ada pengambilan data otomatis tanpa verifikasi. | Rendah |
| Bias data | Asal dan metode pengumpulan data tidak diketahui; indikasi data sintetis. | Korelasi antarprediktor ≈ 0; model linear menjelaskan > 98% varians pada 99% baris; capaian sebelumnya lemah dibanding literatur nyata; 50 skor anomali tak terjelaskan. | Semua kesimpulan dibatasi pada dataset ini; tidak ada generalisasi ke populasi siswa (termasuk Indonesia); anomali tetap dilaporkan dan tidak dibuang. | Tinggi (tidak dapat dihilangkan) |
| Fairness: bias prediksi | Random Forest memprediksi skor terlalu tinggi bagi kelompok yang secara rata-rata berskor rendah. | Bias RF: berkesulitan belajar -0,62 poin; tanpa akses internet -0,73 poin; jarak jauh -0,51 poin; pendapatan rendah -0,29 poin. Model linear: tidak ada bias signifikan pada seluruh kelompok. | Pilih model linear/Huber sebagai model yang direkomendasikan; pantau bias rata-rata per kelompok sebelum penggunaan. | Rendah (model linear); Sedang (bila RF dipakai) |
| Fairness: *fairness through unawareness* | Membuang atribut sensitif dari model tidak otomatis lebih adil. | Tanpa `Learning_Disabilities` dan `Family_Income`, selisih TPR kelas Rendah antarkelompok naik dari 0,017 menjadi 0,145 (disabilitas) dan dari 0,009 menjadi 0,075 (pendapatan); MAE naik 0,17 poin. | Pertahankan atribut tersebut dalam model dan audit hasilnya per kelompok; hanya `Gender` yang aman dibuang (tanpa biaya kinerja). | Sedang |
| Penyalahgunaan | Skor/label dipakai untuk menyeleksi, memeringkat, menolak, atau menyalahkan siswa, keluarga, atau guru; tafsir kausal ('naikkan kehadiran, nilai naik'). | Laju prediksi 'Rendah' lebih tinggi pada kelompok yang aktualnya memang lebih sering Rendah (mis. berkesulitan belajar: 54,0% diprediksi Rendah vs 42,4%); korelasi bukan kausal. | Gunakan hanya untuk menandai kebutuhan dukungan dengan keputusan akhir oleh manusia; larang penggunaan untuk seleksi atau evaluasi individu; cantumkan peringatan non-kausal pada setiap laporan. | Sedang |
| Pihak terdampak | Siswa (khususnya berkesulitan belajar, tanpa akses internet, rumah jauh, pendapatan rendah); orang tua; guru; sekolah dan pembuat kebijakan; peneliti yang memakai ulang hasil. | Kelompok yang paling sering ditandai 'Rendah' adalah kelompok rentan; kesalahan menandai/melewatkan berdampak langsung pada akses dukungan. | Libatkan guru dan konselor dalam interpretasi; sediakan jalur keberatan; laporkan metrik per kelompok. | Sedang |

**Risiko residual secara keseluruhan.** Setelah mitigasi, risiko yang tidak dapat dihilangkan adalah (a) ketidakpastian asal data (tinggi) sehingga hasil tidak dapat dipakai untuk keputusan nyata, (b) potensi stigma dari label "Rendah" (sedang), dan (c) keunikan kombinasi atribut jika data nyata dipakai (sedang). Rekomendasi penggunaan: model linear/Huber dengan seluruh fitur, sebagai alat pendukung keputusan oleh manusia, dengan audit per kelompok sebelum dan sesudah penerapan.

### Keputusan model dan keterbatasan

**Keputusan model.** (1) Model regresi yang direkomendasikan adalah regresi linear (atau Huber bila MAE yang diutamakan); Random Forest dipertahankan sebagai pembanding karena kalah pada RMSE, MAE, bias antarkelompok, dan kesederhanaan. (2) Seluruh 20 fitur dipertahankan; hanya `Gender` yang dapat dibuang tanpa biaya, tetapi dipertahankan agar audit fairness tetap dapat dilakukan. (3) Baris anomali tidak dibuang dan tidak diperbaiki karena asalnya tidak dapat diverifikasi; dampaknya ditangani melalui pelaporan MAE/median selain R² dan model Huber. (4) K-Means tidak dipakai sebagai dasar segmentasi.

**Keterbatasan.** (a) Data kemungkinan sintetis; temuan tidak dapat digeneralisasi (lihat risiko "Bias data"). (b) R² pada *test* sensitif terhadap jumlah anomali sehingga perbandingan antarpenelitian harus memakai MAE/median galat dan CI. (c) Definisi anomali memakai target dan hanya untuk diagnostik. (d) Cut-point `Performance_Level` dihitung dari seluruh data (Tugas 2). (e) Satu *seed* dipakai untuk eksperimen utama; kestabilan terhadap *seed* pembagian hanya diuji untuk model linear dan Huber (RF memakai validasi silang). (f) Tidak ada desain kausal; seluruh hasil adalah asosiasi. (g) Evaluasi fairness terbatas pada atribut yang tersedia dan tidak mencakup ras, etnis, atau wilayah.
