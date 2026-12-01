---
title: "Analisis Faktor-Faktor yang Memengaruhi Performa Akademik Siswa Menggunakan Pendekatan Regresi dan Klasifikasi pada Dataset Student Performance Factors"
author: "Muhamad Fahri Ilham dan Ayyubi Wibowo Sentosa"
date: "Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang, Karawang, Indonesia --- November 2026"
---

**Abstrak.** Penelitian ini menguji faktor-faktor yang berasosiasi dengan skor ujian siswa pada dataset publik *Student Performance Factors* (6.607 siswa, 19 prediktor, lisensi CC0) dengan pendekatan regresi, klasifikasi, dan pengelompokan, serta menilai risiko bias dan penyalahgunaannya. Data dibagi menjadi *train*, *validation*, dan *test* (70/15/15) dengan *seed* tetap; model dibandingkan dengan baseline regresi linear. Regresi linear mengungguli Random Forest pada data *test* (MAE 0,55 vs 1,06 poin; RMSE 2,54 vs 2,68; selisih RMSE berpasangan 0,15 [0,07; 0,26]), karena hubungan fitur dan skor hampir sepenuhnya linear dan aditif. Analisis galat menemukan 50 siswa (0,76%) dengan skor +15 hingga +30 poin di atas prediksi yang tidak dapat dijelaskan oleh fitur mana pun; kelompok ini menyumbang 98% galat kuadrat *test* dan membuat R² tidak stabil (0,80 pada *validation*, 0,63 pada *test*). Kehadiran dan jam belajar mendominasi kontribusi prediktif; dimensi individual (R² 0,53) jauh melampaui dimensi keluarga (0,08) dan sekolah (0,010), dan K-Means tidak menemukan klaster alami. Penilaian risiko menunjukkan bahwa membuang atribut sensitif memperburuk keadilan klasifikasi dan bahwa Random Forest memprediksi skor siswa rentan terlalu tinggi. Karena data kemungkinan sintetis, seluruh temuan dibaca sebagai asosiasi pada dataset ini, bukan sebab-akibat atau generalisasi populasi.

**Kata kunci:** performa akademik; regresi linear; random forest; data sintetis; fairness; reproduksibilitas

## 1. Pendahuluan

Performa akademik siswa merupakan indikator utama keberhasilan pendidikan, tetapi tidak ditentukan oleh kemampuan kognitif semata. Tinjauan sistematis atas literatur 2000 sampai 2024 mengelompokkan determinannya ke dalam faktor individual, keluarga, sekolah, dan sosial (Long & Chen, 2025). Kompleksitas keterkaitan antarfaktor menyulitkan sekolah dan pembuat kebijakan merancang intervensi yang tepat sasaran tanpa pemahaman kuantitatif tentang faktor yang paling besar kontribusinya.

Ketersediaan data pendidikan terbuka memungkinkan pendekatan berbasis data, tetapi menimbulkan dua persoalan metodologis. Pertama, metrik agregat seperti R² dapat menyesatkan bila sebagian kecil pengamatan tidak mengikuti pola umum. Kedua, model yang dipakai untuk menandai siswa membawa risiko bias terhadap kelompok rentan, yang masih kurang terstudi untuk status sosial-ekonomi dan disabilitas (Baker & Hawn, 2022). Penelitian ini menjawab keduanya pada dataset publik *Student Performance Factors* (Lainguyn123, 2026) dengan protokol evaluasi yang dapat direproduksi.

Pertanyaan penelitian: (1) faktor apa yang berkorelasi paling kuat dengan skor ujian; (2) seberapa besar faktor sosial-ekonomi dibandingkan faktor individual; (3) seberapa akurat model regresi memprediksi skor ujian dan model mana yang paling sesuai; dan (4) apakah terdapat pengelompokan siswa dengan pola performa berbeda. Tujuan tambahan adalah menilai risiko privasi, bias, dan penyalahgunaan model. Kontribusi: (a) perbandingan baseline linear, model robust, dan Random Forest dengan CI dan uji kestabilan; (b) identifikasi dan karakterisasi 50 skor anomali yang tidak dapat dijelaskan fitur; (c) audit *fairness* yang menunjukkan bahwa membuang atribut sensitif tidak otomatis lebih adil; dan (d) seluruh data, kode, dan tabel tersedia untuk direproduksi.

## 2. Tinjauan Pustaka

**Faktor individual.** Motivasi, efikasi diri, kecemasan ujian, usia, dan gender konsisten dikaitkan dengan performa akademik (Long & Chen, 2025). Di antara perilaku belajar, kehadiran kelas menonjol: meta-analisis Credé dkk. (2010) pada mahasiswa menemukan korelasi kehadiran dengan nilai kelas ρ = 0,44 (69 sampel, N = 21.195).

**Faktor keluarga dan sosial-ekonomi.** Pendidikan, pendapatan, dan keterlibatan orang tua merupakan determinan penting (Long & Chen, 2025). Meta-analisis Sirin (2005) atas 74 sampel independen (101.157 siswa) menemukan hubungan sedang hingga kuat antara status sosial-ekonomi dan capaian akademik, dengan kekuatan yang bergantung pada unit analisis, sumber data, dan jenis ukuran.

**Faktor sekolah.** Kualifikasi guru dan mutu pengajaran berkontribusi pada variasi capaian (Long & Chen, 2025). Dengan data TIMSS selama dua puluh tahun, Glassow dan Jerrim (2022) menelaah apakah siswa dari latar sosial-ekonomi berbeda memperoleh akses yang tidak setara terhadap guru berkualifikasi lintas negara, sehingga faktor sekolah dan faktor sosial-ekonomi saling terkait.

**Prediksi dengan data mining.** Cortez dan Silva (2008) memprediksi capaian siswa dua sekolah menengah Portugal dan melaporkan bahwa akurasi yang baik tercapai bila nilai periode sebelumnya tersedia, dengan faktor lain seperti absensi serta pendidikan dan pekerjaan orang tua tetap relevan. Hutan acak (Breiman, 2001) lazim dipakai untuk tugas semacam ini, tetapi importance berbasis impuritas dapat bias (Strobl dkk., 2007), sehingga *permutation importance* lebih dianjurkan.

**Bias algoritmik di pendidikan.** Baker dan Hawn (2022) merangkum bahwa bias algoritmik pendidikan paling banyak dipelajari untuk ras, gender, dan kebangsaan, sedangkan status sosial-ekonomi dan disabilitas kurang terstudi. Kriteria *equality of opportunity* (Hardt dkk., 2016) mensyaratkan tingkat positif benar yang setara antarkelompok dan relevan untuk model yang menandai siswa memerlukan dukungan.

**Posisi penelitian.** Penelitian ini menerapkan pendekatan analisis data kuantitatif pada kerangka determinan di atas dengan dua penekanan yang jarang digabungkan: diagnosis keandalan metrik (bagaimana pengamatan anomali membentuk R²) dan audit *fairness* atas atribut kerentanan. Data bersifat sintetis menurut indikasi kami (lihat Bagian 3), sehingga kontribusi terutama bersifat metodologis dan bukan substantif tentang populasi siswa.

## 3. Metode Penelitian

### Data

Dataset *Student Performance Factors* diunggah pengguna lainguyn123 pada Kaggle dengan lisensi CC0 1.0 Universal (diakses 6 September 2026; checksum SHA-256 diverifikasi ulang 16 November 2026: `e8df8c4148ef83fb295ca1c092f2c6ee15272c0a8e3018b769a788ab50e96e97`). Dataset berisi 6.607 siswa dan 20 atribut pada satu waktu (*cross-sectional*; satu baris satu siswa): 19 prediktor yang mencakup dimensi individual (jam belajar, kehadiran, skor sebelumnya, motivasi, tidur, aktivitas fisik, bimbingan belajar, ekstrakurikuler, kesulitan belajar, jenis kelamin), keluarga (keterlibatan dan pendidikan orang tua, pendapatan, akses sumber belajar dan internet), serta sekolah dan lingkungan (kualitas guru, jenis sekolah, jarak ke sekolah, pengaruh teman sebaya), dan satu target, `Exam_Score`. Penerbit tidak menjelaskan metode pengumpulan, periode, maupun wilayah. Pemeriksaan kami (korelasi antarprediktor |ρ| ≤ 0,03; sebaran seragam pada kehadiran dan skor sebelumnya) mengarah pada kemungkinan data sintetis; karena itu hasil dibaca sebagai gambaran hubungan pada dataset ini, bukan populasi tertentu.

### Persiapan data

Seluruh persiapan dilakukan dengan skrip yang dapat dijalankan ulang tanpa mengubah berkas mentah. Pemeriksaan kualitas tidak menemukan duplikat maupun inkonsistensi kategori. Nilai kosong terdapat pada tiga atribut kategorikal (229 baris, 3,47%) dan, karena skor kelompok kosong tidak berbeda nyata dari kelompok terisi (uji Mann–Whitney, p > 0,05), diimputasi dengan modus disertai kolom penanda. Satu skor bernilai 101 melampaui skala dan dibatasi menjadi 100 dengan penanda. *Outlier* jam belajar dan sesi bimbingan dipertahankan karena masuk akal secara substantif. Variabel ordinal dikodekan menurut urutan alaminya, variabel biner 0/1, dan pengaruh teman sebaya secara *one-hot*; standardisasi dilakukan di dalam *pipeline* model untuk mencegah kebocoran.

### Data dan rancangan analisis

Masukan analisis adalah berkas `student_performance_model_ready.csv` hasil Tugas 2 (6.607 baris; satu baris satu siswa; target `Exam_Score`, dengan satu skor 101 yang telah dibatasi menjadi 100). Fitur yang dipakai berjumlah 20 kolom terkodekan yang mewakili 19 prediktor (variabel ordinal dikodekan 0/1/2, biner 0/1, `Peer_Influence` dua kolom *one-hot*). Kolom yang **sengaja tidak dipakai sebagai fitur** adalah `student_id` (kunci), `score_capped` dan `Performance_Level` (turunan target, akan menimbulkan kebocoran), serta penanda *outlier* (turunan fitur). Penanda `*_was_missing` hanya dipakai pada analisis sensitivitas.

Metode lanjutan yang dipilih untuk menjawab pertanyaan analitik 3 adalah **Random Forest Regressor** (Breiman, 2001), sesuai rencana Tugas 1, dengan **regresi linear berganda sebagai baseline**. Pembanding tambahan adalah model rata-rata (*dummy*) sebagai batas bawah dan **regresi robust Huber** (Huber, 1964), yang ditambahkan setelah *error analysis* menunjukkan adanya skor anomali (bagian Hasil). Karena judul penelitian mencakup klasifikasi, target `Performance_Level` (Rendah ≤ 66, Sedang 67–69, Tinggi ≥ 70; tertil dari Tugas 2) diprediksi dengan regresi logistik (baseline) dan Random Forest Classifier. K-Means dipakai sebagai analisis pelengkap untuk pertanyaan analitik 4.

### Pembagian data dan pencegahan kebocoran

Unit analisis adalah siswa. Dataset bersifat *cross-sectional* tanpa ID berulang dan tanpa urutan waktu, sehingga pembagian acak per baris tidak menimbulkan kebocoran antarsiswa maupun antarwaktu. Data dibagi menjadi *train* 4,624 baris (70%), *validation* 991 baris (15%), dan *test* 992 baris (15%) dengan stratifikasi pada desil `Exam_Score` dan *seed* 42. Seluruh pemilihan model dan *hyperparameter* hanya memakai *validation*. Setelah dikunci, model dilatih ulang pada *train + validation* dan dievaluasi **satu kali** pada *test*. Standardisasi dilakukan di dalam *pipeline* sehingga statistik hanya dihitung dari data latih. Catatan: batas `Performance_Level` (66 dan 69) berasal dari tertil seluruh data pada Tugas 2; karena berupa dua bilangan bulat tetap, dampaknya terhadap kebocoran dinilai dapat diabaikan, tetapi dicatat sebagai keterbatasan.

### Pelatihan, tuning, dan evaluasi

*Hyperparameter* Random Forest dipilih dengan *grid search* pada *validation* (`max_depth` ∈ {10, tanpa batas}, `min_samples_leaf` ∈ {1, 2, 5, 10}, `max_features` ∈ {0,15; 0,25; 0,33; 0,6}, 200 pohon; 32 kombinasi) berdasarkan RMSE terendah. Kombinasi terpilih: `max_depth` = tanpa batas, `min_samples_leaf` = 2, `max_features` = 0,33; model akhir memakai 500 pohon. Untuk klasifikasi, kombinasi dipilih berdasarkan *macro-F1* validation. Metrik regresi adalah RMSE, MAE, dan R². Ketidakpastian pada *test* dinyatakan dengan *bootstrap* 2.000 resampel (persentil 95%), dan kestabilan dinilai dengan validasi silang 5-lipatan × 3 ulangan pada data *development* (*train + validation*) serta 30 *seed* pembagian data yang berbeda. Metrik klasifikasi adalah akurasi, *macro-F1*, *balanced accuracy*, *recall* per kelas, dan proporsi kesalahan dua tingkat (Rendah ↔ Tinggi). Seluruh eksperimen memakai Python 3.12.3, scikit-learn 1.9.1 (Pedregosa dkk., 2011), dan *seed* tunggal 42.

### Analisis galat, kontribusi faktor, sensitivitas, dan fairness

*Error analysis* memeriksa residual (uji Breusch–Pagan dan bentuk sebaran), penguraian galat, dan galat per segmen. Analisis per segmen memakai prediksi *out-of-fold* (5-lipatan) atas seluruh 6.607 baris agar tiap segmen cukup besar. Kontribusi faktor dinilai dengan *permutation importance* pada *test* (30 pengacakan; per fitur dan per dimensi), koefisien terstandar linear, dan ablasi dimensi. Karena impuritas Random Forest bias terhadap variabel dengan banyak nilai (Strobl dkk., 2007), importance bawaan hanya dipakai sebagai pembanding. Sensitivitas diuji terhadap keputusan *cleaning* dan atribut sensitif. Evaluasi *fairness* memakai *equal opportunity* (selisih TPR kelas Rendah antarkelompok; Hardt dkk., 2016), selisih laju prediksi, dan bias rata-rata regresi per kelompok dengan CI *bootstrap*. Pengelompokan memakai K-Means pada 13 fitur numerik dan ordinal terstandar, dengan k dipilih dari *silhouette* (Rousseeuw, 1987) dan dibandingkan dengan data yang kolomnya diacak independen sebagai pembanding nol.

## 4. Hasil

### Gambaran data (EDA)

Pada analisis eksploratif, `Attendance` (ρ = 0,67) dan `Hours_Studied` (ρ = 0,48) memiliki hubungan terkuat dengan `Exam_Score`, diikuti `Previous_Scores`, `Access_to_Resources`, `Parental_Involvement`, dan `Tutoring_Sessions` (ρ 0,16--0,19). Prediktor hampir tidak saling berkorelasi (|ρ| ≤ 0,03) sehingga multikolinearitas bukan masalah. Dimensi individual menjelaskan R² validasi silang 0,625, jauh di atas dimensi keluarga (0,077) dan sekolah (0,023). Sekitar 98% skor berada pada rentang 60--75.

### Kinerja model regresi

Tabel 1 menyajikan kinerja pada data *test* (992 siswa). Seluruh model jauh melampaui model rata-rata (RMSE 4,18). Baseline regresi linear mencapai MAE 0,55 poin dan R² 0,63, sedangkan Random Forest tidak lebih baik: RMSE 2,68, MAE 1,06, R² 0,59. Selisih RMSE berpasangan (Random Forest − linear) adalah +0,150 [0,067; 0,255]; seluruh interval berada di atas nol, sehingga **baseline linear lebih baik secara konsisten**. Regresi Huber memberi MAE sedikit lebih rendah (0,514) tetapi RMSE dan R² praktis sama dengan model linear.

**Tabel 1.** Kinerja regresi pada data *test* (model dilatih pada *train + validation*).

| Model | RMSE [CI 95%] | MAE [CI 95%] | R² [CI 95%] |
|---------------|---------------|---------------|---------------|
| Rata-rata (dummy) | 4,18 [3,71; 4,71] | 2,92 [2,75; 3,12] | -0,00 [-0,01; -0,00] |
| Regresi linear (baseline) | 2,54 [1,67; 3,31] | 0,55 [0,41; 0,72] | 0,63 [0,50; 0,80] |
| Regresi robust (Huber) | 2,54 [1,67; 3,31] | 0,51 [0,38; 0,69] | 0,63 [0,50; 0,80] |
| Random Forest | 2,68 [1,92; 3,41] | 1,06 [0,92; 1,23] | 0,59 [0,47; 0,74] |

**Tabel 2.** Kinerja pada *validation* dan validasi silang berulang (5-lipatan × 3, n = 15 lipatan).

| Model | R² validation | RMSE validation | R² CV (rata-rata ± SD) | RMSE CV | MAE CV |
|--------------|--------|--------|--------------|-------|-------|
| Regresi linear | 0,802 | 1,63 | 0,748 ± 0,068 | 1,91 | 0,475 |
| Regresi robust (Huber) | 0,804 | 1,63 | 0,748 ± 0,070 | 1,91 | 0,432 |
| Random Forest | 0,719 | 1,95 | 0,674 ± 0,058 | 2,18 | 1,037 |

Angka R² tidak stabil antarpembagian data: 0,80 pada *validation*, 0,63 pada *test*, dan 0,75 rata-rata validasi silang untuk model linear yang sama, dengan CI *bootstrap* *test* yang lebar ([0,50; 0,80]). Penyebabnya diuraikan pada bagian *error analysis*: R² ditentukan oleh jumlah baris anomali yang kebetulan jatuh pada suatu bagian data, bukan oleh kualitas model pada sebagian besar siswa. Pada 30 *seed* pembagian berbeda, R² *test* model linear berkisar 0,59 hingga 0,86 (rata-rata 0,71, SD 0,06) dan berkorelasi -0,89 dengan jumlah anomali pada *test*, sedangkan MAE jauh lebih stabil (0,40 hingga 0,60).

![Prediksi versus aktual pada data test. Titik jauh di atas garis putus-putus adalah skor anomali.](figures/fig11_prediksi_vs_aktual.png){width=100%}



### Kinerja klasifikasi `Performance_Level`

Regresi logistik mencapai akurasi 0,952 dan *macro-F1* 0,948 (Tabel 3), jauh di atas model mayoritas (*macro-F1* 0,20). Random Forest Classifier lebih rendah (akurasi 0,865), konsisten dengan temuan regresi. Kesalahan dua tingkat (Rendah ↔ Tinggi) hampir tidak terjadi (≤ 0,4%); kesalahan hampir seluruhnya terjadi di batas kelas bersebelahan. Tingginya akurasi bersifat wajar karena label diturunkan dari skor yang hampir deterministik terhadap fitur (lihat bagian berikut).

**Tabel 3.** Kinerja klasifikasi pada data *test*.

| Model | Akurasi [CI 95%] | Macro-F1 [CI 95%] | Recall Rendah / Sedang / Tinggi | Salah dua tingkat |
|--------------|------------|------------|------------|------|
| Mayoritas (dummy) | 0,436 [0,408; 0,468] | 0,203 [0,193; 0,212] | 1,00 / 0,00 / 0,00 | 24,6% |
| Regresi logistik (baseline) | 0,952 [0,939; 0,966] | 0,948 [0,933; 0,962] | 0,97 / 0,95 / 0,92 | 0,3% |
| Random Forest Classifier | 0,865 [0,844; 0,886] | 0,858 [0,834; 0,879] | 0,94 / 0,80 / 0,82 | 0,4% |
| Regresi linear → dibinkan | 0,941 [0,925; 0,955] | 0,937 [0,922; 0,953] | 0,95 / 0,93 / 0,94 | 0,3% |
| Random Forest regresi → dibinkan | 0,857 [0,835; 0,879] | 0,854 [0,831; 0,876] | 0,86 / 0,90 / 0,79 | 0,3% |



### Analisis galat: dua populasi dalam satu target

**Temuan utama.** Residual model linear *out-of-fold* pada 6.607 baris membentuk **dua kelompok yang terpisah tegas**. Sebanyak 50 baris (0,76%) memiliki residual antara +14,9 dan +30,0 poin; seluruhnya positif, dengan skor aktual 78 hingga 100 (rata-rata 89,2). Seluruh 6,557 baris lainnya memiliki galat absolut tidak lebih dari 1,61 poin, dengan simpangan baku residual 0,347 — hanya sedikit di atas simpangan baku galat pembulatan skor bilangan bulat (0,289). Dengan kata lain, untuk lebih dari 99% siswa skor ujian hampir merupakan fungsi linear dari fitur ditambah pembulatan, sedangkan sekitar 0,8% siswa memperoleh skor jauh lebih tinggi daripada yang diindikasikan seluruh fitur. Definisi "anomali" ini memakai target sehingga hanya berfungsi sebagai alat diagnostik, bukan metrik operasional.

**Anomali tidak dapat diprediksi dari fitur.** *Area under the curve* untuk memprediksi status anomali dari 20 fitur hanya 0,45 (regresi logistik) dan 0,56 (Random Forest), setara tebakan acak. Dari 19 uji asosiasi (numerik dan kategorikal), nilai p terkecil adalah 0,020 (Physical_Activity), tidak lolos koreksi Bonferroni (ambang 0,0026). Asal anomali tidak dapat dijelaskan dari data yang tersedia; konsisten dengan dugaan data sintetis, anomali ini kemungkinan berasal dari mekanisme pembangkitan atau galat entri yang tidak terekam.

**Dampak pada metrik.** Pada *test* terdapat 10 baris anomali (1,0% dari data) yang menyumbang 97,8% dari total galat kuadrat model linear (Tabel 4). Pada baris non-anomali, model linear nyaris sempurna (RMSE 0,38; R² 0,987), sedangkan Random Forest jauh lebih lemah (RMSE 1,05; R² 0,90) karena pohon keputusan mengaproksimasi fungsi linear aditif dengan fungsi tangga. Model linear juga memiliki bias -0,15 poin pada baris normal karena anomali menggeser intersep metode kuadrat terkecil; regresi Huber menghilangkan bias ini (0,001) dan menurunkan MAE baris normal dari 0,304 menjadi 0,268.

**Tabel 4.** Penguraian galat pada data *test*. "Normal" = baris non-anomali.

| Model | % galat kuadrat dari anomali | RMSE semua | RMSE normal | MAE semua | MAE normal | R² semua | R² normal | Bias normal |
|-------------|--------|-----|-----|-----|-----|-----|-----|-----|
| Regresi linear | 97,8% | 2,54 | 0,38 | 0,549 | 0,304 | 0,631 | 0,987 | -0,154 |
| Regresi robust (Huber) | 98,4% | 2,54 | 0,32 | 0,514 | 0,268 | 0,632 | 0,991 | 0,001 |
| Random Forest | 84,7% | 2,68 | 1,05 | 1,057 | 0,822 | 0,588 | 0,900 | -0,198 |

**Diagnostik residual.** Pada baris normal, residual model linear tidak miring (*skewness* -0,06) dan tidak berekor berat (kurtosis ekses -0,45). Uji Breusch–Pagan menunjukkan heteroskedastisitas yang signifikan secara statistik (LM = 83,2; p < 0,001), tetapi fitur hanya menjelaskan 8,5% varians residual kuadrat sehingga dampak praktisnya kecil. Rata-rata residual per oktil `Attendance` dan `Hours_Studied` pada baris normal tidak menunjukkan pola kelengkungan (panel kanan gambar galat per segmen), sehingga asumsi linearitas dapat diterima.

![Diagnostik residual. Titik merah = baris anomali.](figures/fig14_residual_diagnostik.png){width=92%}

**Galat per segmen.** Pada seluruh segmen demografis, bias model linear mendekati nol (|bias| ≤ 0,05 poin) dan MAE baris normal hampir sama (0,31 sampai 0,38). MAE total sedikit lebih tinggi pada siswa dengan kesulitan belajar (0,68 vs 0,46), tetapi perbedaan ini sebagian besar berasal dari proporsi anomali yang lebih tinggi pada kelompok itu (1,44% vs 0,68%; selisih ini tidak signifikan setelah koreksi uji ganda). Sebaliknya, Random Forest memprediksi skor **terlalu tinggi secara sistematis** pada kelompok yang secara rata-rata berskor lebih rendah: bias -0,62 poin pada siswa berkesulitan belajar dan -0,73 poin pada siswa tanpa akses internet (nilai negatif = prediksi terlalu tinggi).

**Tabel 5.** Galat per segmen (prediksi *out-of-fold* seluruh data).

| Segmen | n | % anomali | MAE linear | MAE linear (normal) | Bias RF | MAE RF |
|------------------|-----|------|-------|---------|------|------|
| Tanpa kesulitan belajar | 5912 | 0,68% | 0,459 | 0,307 | 0,05 | 0,99 |
| Dengan kesulitan belajar | 695 | 1,44% | 0,677 | 0,380 | -0,62 | 1,43 |
| Akses internet: ada | 6108 | 0,74% | 0,474 | 0,312 | 0,03 | 1,01 |
| Akses internet: tidak ada | 499 | 1,00% | 0,581 | 0,346 | -0,73 | 1,40 |
| Jarak rumah: dekat | 3951 | 0,71% | 0,475 | 0,313 | 0,14 | 1,00 |
| Jarak rumah: jauh | 658 | 1,22% | 0,585 | 0,329 | -0,51 | 1,33 |
| Pendapatan: rendah | 2672 | 0,71% | 0,457 | 0,305 | -0,29 | 1,06 |
| Pendapatan: tinggi | 1269 | 1,10% | 0,584 | 0,335 | 0,38 | 1,11 |
| Perempuan | 2793 | 0,79% | 0,506 | 0,318 | -0,03 | 1,07 |
| Laki-laki | 3814 | 0,73% | 0,465 | 0,312 | -0,02 | 1,02 |



### Kontribusi faktor (asosiasi prediktif, bukan sebab-akibat)

*Permutation importance* pada *test* menempatkan `Attendance` (penurunan R² 0,61 pada model linear dan 0,55 pada Random Forest) dan `Hours_Studied` (0,33 dan 0,28) jauh di atas faktor lain (Tabel 6). Pada model linear, kenaikan satu simpangan baku `Attendance` berasosiasi dengan +2,29 poin skor dan `Hours_Studied` dengan +1,79 poin. Faktor berikutnya (`Access_to_Resources`, `Previous_Scores`, `Parental_Involvement`, `Tutoring_Sessions`) memberi kontribusi satu orde lebih kecil (ΔR² 0,044 sampai 0,067). `Gender_Male`, `Sleep_Hours`, `School_Type_Private` tidak memiliki koefisien yang berbeda dari nol. Peringkat dari kedua model sangat selaras (korelasi Spearman 0,96), dan peringkat importance bawaan (impuritas) Random Forest juga sejalan (0,80).

**Tabel 6.** Delapan fitur dengan kontribusi prediktif terbesar.

| Fitur | Dimensi | ΔR² acak (linear) | ΔR² acak (RF) | Koefisien terstandar [CI 95%] |
|---------------|-------------|--------|--------|---------------|
| Attendance | Individual/akademik | 0,606 | 0,555 | 2,29 [2,25; 2,34] |
| Hours_Studied | Individual/akademik | 0,327 | 0,277 | 1,79 [1,74; 1,84] |
| Access_to_Resources | Keluarga/sosial-ekonomi | 0,067 | 0,040 | 0,70 [0,65; 0,75] |
| Previous_Scores | Individual/akademik | 0,057 | 0,041 | 0,71 [0,65; 0,76] |
| Parental_Involvement | Keluarga/sosial-ekonomi | 0,057 | 0,035 | 0,68 [0,62; 0,73] |
| Tutoring_Sessions | Individual/akademik | 0,044 | 0,022 | 0,61 [0,56; 0,67] |
| Peer_Influence_Positive | Sekolah/lingkungan | 0,024 | 0,004 | 0,56 [0,50; 0,61] |
| Parental_Education_Level | Keluarga/sosial-ekonomi | 0,019 | 0,007 | 0,37 [0,32; 0,41] |

Pada tingkat dimensi (Tabel 7), model yang hanya memakai dimensi individual/akademik mencapai R² 0,53 pada *test*, jauh di atas dimensi keluarga/sosial-ekonomi (0,08) dan sekolah/lingkungan (0,010), dibandingkan 0,63 untuk seluruh fitur. Tiga fitur (`Hours_Studied`, `Attendance`, `Previous_Scores`) saja sudah memberi R² 0,50. Pola ini mengonfirmasi hasil EDA Tugas 2 (R² validasi silang 0,625; 0,077; dan 0,023). Pembagian kontribusi antardimensi bersifat tidak aditif karena dimensi saling melengkapi, sehingga angka ini dibaca sebagai urutan kepentingan, bukan persentase penjelasan.

**Tabel 7.** Ablasi dan *permutation importance* per dimensi (data *test*).

| Dimensi | Kolom | R² test: hanya dimensi ini (linear) | R² test (RF) | ΔR² bila dimensi diacak (linear) |
|---------------|-----|---------------|--------|---------------|
| Individual/akademik | 10 | 0,533 | 0,517 | 1,086 |
| Keluarga/sosial-ekonomi | 5 | 0,075 | 0,064 | 0,161 |
| Sekolah/lingkungan | 5 | 0,010 | 0,000 | 0,029 |
| Semua fitur | 20 | 0,631 | 0,588 | - |

![Importance fitur: permutation importance (linear dan Random Forest) dan koefisien terstandar linear dengan CI bootstrap.](figures/fig16_importance_fitur.png){width=100%}


**Batas tafsir.** Seluruh angka di atas adalah asosiasi prediktif pada satu dataset observasional. Koefisien dan *importance* tidak boleh dibaca sebagai efek intervensi: misalnya, +2,29 poin per simpangan baku kehadiran tidak berarti bahwa mewajibkan kehadiran akan menaikkan skor sebesar itu. Tidak ada desain kausal (eksperimen, variabel instrumental, atau data longitudinal) dalam penelitian ini.

### Sensitivitas terhadap keputusan *cleaning* dan atribut

Keputusan *cleaning* Tugas 2 tidak memengaruhi kesimpulan (Tabel 8). Menambahkan penanda *missing* (V1), melatih tanpa 5419 baris yang tidak diimputasi (V2), atau menghapus baris `score_capped` (V3) mengubah MAE kurang dari 0,005 poin, sehingga imputasi modus dan pembatasan skor 101 dinilai aman. Menghapus `Gender` (V4a) juga tidak berdampak (MAE 0,5489 vs 0,5487). Sebaliknya, menghapus `Learning_Disabilities` dan `Family_Income` bersama `Gender` (V4b) menaikkan MAE dari 0,55 menjadi 0,72 poin dan menurunkan R² dari 0,63 menjadi 0,62: kedua atribut itu membawa informasi yang nyata. Pelatihan tanpa anomali (V5, hanya diagnostik) menyamai kinerja Huber, menegaskan bahwa Huber sudah menyerap sebagian besar pengaruh anomali tanpa perlu mengetahuinya.

**Tabel 8.** Analisis sensitivitas pada data *test* yang sama.

| Varian | R² linear | MAE linear | MAE normal linear | R² Huber | MAE Huber | MAE normal Huber |
|----------------------|-----|-----|-------|-----|-----|-------|
| V0 Dasar (20 fitur) | 0,631 | 0,549 | 0,304 | 0,632 | 0,514 | 0,268 |
| V1 + penanda missing | 0,631 | 0,549 | 0,304 | 0,632 | 0,513 | 0,267 |
| V2 Latih tanpa baris diimputasi | 0,631 | 0,550 | 0,305 | 0,632 | 0,515 | 0,268 |
| V3 Latih tanpa baris score_capped | 0,631 | 0,545 | 0,300 | 0,632 | 0,514 | 0,268 |
| V4a Tanpa Gender | 0,631 | 0,549 | 0,304 | 0,632 | 0,514 | 0,268 |
| V4b Tanpa Gender, Learning_Disabilities, Family_Income | 0,617 | 0,720 | 0,476 | 0,617 | 0,705 | 0,460 |
| V5 (diagnostik) Latih tanpa anomali | 0,632 | 0,514 | 0,268 | 0,632 | 0,514 | 0,268 |


### Pengelompokan siswa (K-Means)

Pemilihan k berdasarkan *silhouette* menghasilkan k = 2, tetapi nilainya hanya 0,062, tidak lebih baik daripada data yang kolomnya diacak independen (0,068), sehingga **tidak ada struktur klaster alami**. Klaster yang terbentuk hanya membelah siswa menurut `Parental_Education_Level` (rata-rata terstandar 0,89 vs -0,90), tidak stabil (ARI antar-seed 0,44; antar-subsampel 0,35), dan hampir tidak berkaitan dengan skor (η² = 0,0047 pada *test*). Sebagai perbandingan, segmen 2×2 berdasarkan median `Hours_Studied` dan `Attendance` (Tugas 2) menjelaskan η² = 0,349 dari varians skor. Jawaban atas pertanyaan analitik 4: pengelompokan yang bermakna terhadap kinerja tidak muncul dari K-Means; pembedaan siswa lebih berguna bila didasarkan langsung pada kehadiran dan jam belajar.



## 5. Pembahasan

**Hubungan linear dan aditif.** Keunggulan baseline linear atas Random Forest, MAE pada baris non-anomali yang hanya sedikit di atas galat pembulatan skor bilangan bulat, dan tidak adanya pola kelengkungan pada residual menunjukkan bahwa pada data ini skor dihasilkan hampir sepenuhnya oleh kombinasi linear fitur. Model nonlinear fleksibel tidak memberi manfaat tambahan, dan pada praktiknya malah kehilangan presisi. Pelajaran metodologisnya: baseline sederhana harus selalu dikalahkan secara berpasangan dengan CI sebelum model kompleks dipilih.

**Keandalan metrik.** Angka R² berpindah dari 0,80 ke 0,63 untuk model yang sama hanya karena 10 siswa anomali jatuh ke *test*; pada 30 *seed* berbeda korelasi antara jumlah anomali dan R² mencapai -0,89. Studi yang hanya melaporkan satu angka R² dari satu pembagian data dapat salah menilai kualitas model. Kami merekomendasikan pelaporan MAE dan median galat, interval *bootstrap*, dan uji beberapa *seed*, serta penguraian galat yang memisahkan pengamatan di luar pola.

**Implikasi untuk sekolah.** Kehadiran dan jam belajar adalah sinyal prediktif terkuat sehingga berguna sebagai indikator pemantauan dini, tetapi tidak boleh ditafsirkan kausal: dataset observasional ini tidak mendukung klaim bahwa memperbanyak kehadiran atau jam belajar akan menaikkan skor sebesar koefisien model. Faktor keluarga memiliki kontribusi kecil namun nyata, dan atribut seperti kesulitan belajar dan akses internet penting untuk audit kesetaraan walau kecil kontribusinya terhadap akurasi.

### Perbandingan dengan penelitian terdahulu

**Kehadiran.** Meta-analisis Credé, Roch, dan Kieszczynka (2010) menemukan korelasi kehadiran dengan nilai kelas ρ = 0,44 (69 sampel, N = 21.195) pada mahasiswa. Pada dataset ini korelasi `Attendance` dengan `Exam_Score` lebih kuat (r = 0,58; ρ = 0,67 pada EDA Tugas 2). Arah temuan sejalan dengan literatur, tetapi besarnya melampaui rentang yang lazim pada data nyata, sehingga tidak boleh dijadikan estimasi efek kehadiran bagi populasi siswa mana pun.

**Capaian sebelumnya.** Cortez dan Silva (2008) menggunakan data dua sekolah menengah Portugal dan melaporkan bahwa akurasi prediksi yang baik tercapai bila nilai periode pertama dan/atau kedua tersedia, meskipun fitur lain (jumlah absen, pekerjaan dan pendidikan orang tua, konsumsi alkohol) juga relevan. Pada dataset ini `Previous_Scores` hanya berkontribusi kecil (ΔR² 0,057; korelasi 0,18), berlawanan dengan pola bahwa capaian sebelumnya merupakan prediktor kuat pada data pendidikan nyata. Ini menambah indikasi bahwa data bersifat sintetis (untuk pembahasan penggunaan data sintetis, lihat Jordon dkk., 2022).

**Faktor keluarga dan sosial-ekonomi.** Sirin (2005) menyimpulkan hubungan sedang hingga kuat antara status sosial-ekonomi dan capaian akademik, dan tinjauan sistematis Long dan Chen (2025) menempatkan pendidikan, pendapatan, dan keterlibatan orang tua sebagai faktor penting. Pada dataset ini dimensi keluarga hanya menjelaskan R² 0,08 dibandingkan 0,53 untuk dimensi individual; `Family_Income` memiliki korelasi hanya 0,10 dengan skor. Arah efeknya sesuai (lebih tinggi, lebih baik) namun besarnya jauh lebih kecil daripada yang dilaporkan literatur; tinjauan Long dan Chen (2025) juga mencatat bahwa dimensi individual (motivasi, efikasi diri) berpengaruh, sehingga dominasi dimensi individual di sini tidak bertentangan, hanya lebih ekstrem.

**Faktor sekolah.** Glassow dan Jerrim (2022) menelaah dengan data TIMSS selama dua puluh tahun apakah siswa dari latar sosial-ekonomi berbeda memperoleh akses yang tidak setara terhadap guru berkualifikasi. Pertanyaan itu berada pada tingkat sistem pendidikan dan tidak dapat diuji pada dataset ini: atribut sekolah tidak memiliki identitas sekolah sehingga pengaruh antarsekolah tidak dapat dipisahkan, dan `Teacher_Quality` hanya memberi ΔR² 0,010.

**Metode.** Keunggulan model linear atas *Random Forest* pada data ini menyiratkan bahwa hubungan dalam data bersifat aditif dan linear; dalam situasi demikian model nonlinear fleksibel tidak memberi manfaat tambahan dan justru kehilangan presisi (Breiman, 2001, menekankan bahwa kekuatan hutan acak terletak pada interaksi dan nonlinearitas yang tidak ada di sini). Temuan bahwa peringkat *permutation importance* dan impuritas cukup sejalan (ρ = 0,80) wajar karena prediktor nyaris tidak berkorelasi; bias importance impuritas yang dilaporkan Strobl dkk. (2007) lebih menonjol bila prediktor berbeda dalam jumlah kategori atau skala pengukuran.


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

Register risiko lengkap (Tabel 11 pada laporan Tugas 3) tersedia pada `docs/milestones/tugas-3/penilaian_risiko.md`.

**Risiko residual secara keseluruhan.** Setelah mitigasi, risiko yang tidak dapat dihilangkan adalah (a) ketidakpastian asal data (tinggi) sehingga hasil tidak dapat dipakai untuk keputusan nyata, (b) potensi stigma dari label "Rendah" (sedang), dan (c) keunikan kombinasi atribut jika data nyata dipakai (sedang). Rekomendasi penggunaan: model linear/Huber dengan seluruh fitur, sebagai alat pendukung keputusan oleh manusia, dengan audit per kelompok sebelum dan sesudah penerapan.

### Keputusan model dan keterbatasan

**Keputusan model.** (1) Model regresi yang direkomendasikan adalah regresi linear (atau Huber bila MAE yang diutamakan); Random Forest dipertahankan sebagai pembanding karena kalah pada RMSE, MAE, bias antarkelompok, dan kesederhanaan. (2) Seluruh 20 fitur dipertahankan; hanya `Gender` yang dapat dibuang tanpa biaya, tetapi dipertahankan agar audit fairness tetap dapat dilakukan. (3) Baris anomali tidak dibuang dan tidak diperbaiki karena asalnya tidak dapat diverifikasi; dampaknya ditangani melalui pelaporan MAE/median selain R² dan model Huber. (4) K-Means tidak dipakai sebagai dasar segmentasi.

**Keterbatasan.** (a) Data kemungkinan sintetis; temuan tidak dapat digeneralisasi (lihat risiko "Bias data"). (b) R² pada *test* sensitif terhadap jumlah anomali sehingga perbandingan antarpenelitian harus memakai MAE/median galat dan CI. (c) Definisi anomali memakai target dan hanya untuk diagnostik. (d) Cut-point `Performance_Level` dihitung dari seluruh data (Tugas 2). (e) Satu *seed* dipakai untuk eksperimen utama; kestabilan terhadap *seed* pembagian hanya diuji untuk model linear dan Huber (RF memakai validasi silang). (f) Tidak ada desain kausal; seluruh hasil adalah asosiasi. (g) Evaluasi fairness terbatas pada atribut yang tersedia dan tidak mencakup ras, etnis, atau wilayah.

## 6. Kesimpulan

1. **Faktor terkuat.** `Attendance` dan `Hours_Studied` mendominasi (ΔR² *permutation* 0,61 dan 0,33; koefisien terstandar +2,29 dan +1,79 poin per SD); faktor lain memberi kontribusi satu orde lebih kecil.
2. **Sosial-ekonomi vs individual.** Dimensi individual (R² *test* 0,53) jauh melampaui keluarga/sosial-ekonomi (0,08) dan sekolah/lingkungan (0,010); pada data ini pengaruh sosial-ekonomi jauh lebih lemah daripada yang dilaporkan literatur.
3. **Akurasi model.** Regresi linear paling sesuai: MAE 0,55 poin ([0,41; 0,72]), melampaui Random Forest. R² (0,63 pada *test*) tidak stabil karena 50 skor anomali yang tak dapat diprediksi; klasifikasi tiga tingkat mencapai akurasi 0,95.
4. **Pengelompokan.** K-Means tidak menemukan klaster alami (*silhouette* 0,062 setara data teracak 0,068); segmentasi sederhana berdasarkan kehadiran dan jam belajar lebih informatif.
5. **Risiko.** Model linear tidak menunjukkan bias signifikan antarkelompok dan menandai siswa Rendah dengan *recall* ≥ 0,96 di semua kelompok; membuang `Learning_Disabilities` dan `Family_Income` justru memperbesar kesenjangan TPR (dari 0,017 menjadi 0,145).

Saran: penelitian lanjutan sebaiknya memakai data pendidikan nyata dengan identitas sekolah dan pengukuran longitudinal untuk menguji efek kausal, serta mengaudit model terhadap kelompok yang lebih luas.

## Deklarasi

**Kontribusi penulis.** Muhamad Fahri Ilham: konseptualisasi, akuisisi dan kurasi data, profiling, *cleaning*, EDA, dan perangkat lunak *pipeline* data. Ayyubi Wibowo Sentosa: metodologi pemodelan, analisis formal dan validasi, penilaian risiko, visualisasi hasil model, dan penulisan naskah. Kedua penulis menelaah dan menyunting naskah akhir.

**Pendanaan.** Penelitian ini tidak menerima pendanaan eksternal.

**Konflik kepentingan.** Penulis menyatakan tidak ada konflik kepentingan.

**Etika.** Penelitian memakai dataset publik berlisensi CC0 yang tidak memuat nama, alamat, atau ID asli; tidak ada subjek manusia yang dilibatkan secara langsung. Risiko privasi kombinasi atribut dinilai pada Bagian 5.

**Penggunaan alat bantu AI.** Asisten AI (Claude, Anthropic) digunakan untuk membantu penyusunan kode analisis, draf naskah, dan penyuntingan. Seluruh hasil dihasilkan dari kode pada repositori dan penulis bertanggung jawab penuh atas isi naskah.

**Ketersediaan data dan kode.** Data mentah, data terolah, kode, tabel, dan gambar tersedia pada https://github.com/fchrylhm/big-data-kelompok-06-tugas2 (rilis `final`: https://github.com/fchrylhm/big-data-kelompok-06-tugas2/releases/tag/final). Kode dan dokumen berlisensi MIT; dataset tetap CC0 1.0. Perintah reproduksi: `bash run_all.sh` (lihat README). Checksum data mentah: `e8df8c4148ef83fb295ca1c092f2c6ee15272c0a8e3018b769a788ab50e96e97`.

## Daftar Pustaka

- Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education, 32*(4), 1052–1092. https://doi.org/10.1007/s40593-021-00285-9
- Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. Dalam A. Brito & J. Teixeira (Ed.), *Proceedings of 5th Future Business Technology Conference* (hlm. 5–12). EUROSIS-ETI.
- Credé, M., Roch, S. G., & Kieszczynka, U. M. (2010). Class attendance in college: A meta-analytic review of the relationship of class attendance with grades and student characteristics. *Review of Educational Research, 80*(2), 272–295. https://doi.org/10.3102/0034654310362998
- Glassow, L. N., & Jerrim, J. (2022). Is inequitable teacher sorting on the rise? Cross-national evidence from 20 years of TIMSS. *Large-scale Assessments in Education, 10*(1), Artikel 6. https://doi.org/10.1186/s40536-022-00125-9
- Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. *Advances in Neural Information Processing Systems, 29*, 3315–3323.
- Huber, P. J. (1964). Robust estimation of a location parameter. *The Annals of Mathematical Statistics, 35*(1), 73–101.
- Jordon, J., Szpruch, L., Houssiau, F., Bottarelli, M., Cherubin, G., Maple, C., Cohen, S. N., & Weller, A. (2022). Synthetic data – what, why and how? *arXiv:2205.03257*. https://doi.org/10.48550/arXiv.2205.03257
- Lainguyn123. (2026). *Student Performance Factors* [Dataset]. Kaggle. https://www.kaggle.com/datasets/lainguyn123/student-performance-factors (CC0 1.0; diakses 6 September 2026).
- Long, W., & Chen, C. J. (2025). Factors affecting student academic performance: A systematic review. *International Journal on Studies in Education, 7*(1), 1–47.
- Pedregosa, F., Varoquaux, G., Gramfort, A., dkk. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
- Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65.
- Sirin, S. R. (2005). Socioeconomic status and academic achievement: A meta-analytic review of research. *Review of Educational Research, 75*(3), 417–453. https://doi.org/10.3102/00346543075003417
- Strobl, C., Boulesteix, A.-L., Zeileis, A., & Hothorn, T. (2007). Bias in random forest variable importance measures: Illustrations, sources and a solution. *BMC Bioinformatics, 8*, 25. https://doi.org/10.1186/1471-2105-8-25
