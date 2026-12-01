# Draf bagian Metode Analitik dan Hasil (artikel)

### Data dan rancangan analisis

Masukan analisis adalah berkas `student_performance_model_ready.csv` hasil Tugas 2 (6.607 baris; satu baris satu siswa; target `Exam_Score`, dengan satu skor 101 yang telah dibatasi menjadi 100). Fitur yang dipakai berjumlah 20 kolom terkodekan yang mewakili 19 prediktor (variabel ordinal dikodekan 0/1/2, biner 0/1, `Peer_Influence` dua kolom *one-hot*). Kolom yang **sengaja tidak dipakai sebagai fitur** adalah `student_id` (kunci), `score_capped` dan `Performance_Level` (turunan target, akan menimbulkan kebocoran), serta penanda *outlier* (turunan fitur). Penanda `*_was_missing` hanya dipakai pada analisis sensitivitas.

Metode lanjutan yang dipilih untuk menjawab pertanyaan analitik 3 adalah **Random Forest Regressor** (Breiman, 2001), sesuai rencana Tugas 1, dengan **regresi linear berganda sebagai baseline**. Pembanding tambahan adalah model rata-rata (*dummy*) sebagai batas bawah dan **regresi robust Huber** (Huber, 1964), yang ditambahkan setelah *error analysis* menunjukkan adanya skor anomali (bagian Hasil). Karena judul penelitian mencakup klasifikasi, target `Performance_Level` (Rendah ≤ 66, Sedang 67–69, Tinggi ≥ 70; tertil dari Tugas 2) diprediksi dengan regresi logistik (baseline) dan Random Forest Classifier. K-Means dipakai sebagai analisis pelengkap untuk pertanyaan analitik 4.

### Pembagian data dan pencegahan kebocoran

Unit analisis adalah siswa. Dataset bersifat *cross-sectional* tanpa ID berulang dan tanpa urutan waktu, sehingga pembagian acak per baris tidak menimbulkan kebocoran antarsiswa maupun antarwaktu. Data dibagi menjadi *train* 4,624 baris (70%), *validation* 991 baris (15%), dan *test* 992 baris (15%) dengan stratifikasi pada desil `Exam_Score` dan *seed* 42. Seluruh pemilihan model dan *hyperparameter* hanya memakai *validation*. Setelah dikunci, model dilatih ulang pada *train + validation* dan dievaluasi **satu kali** pada *test*. Standardisasi dilakukan di dalam *pipeline* sehingga statistik hanya dihitung dari data latih. Catatan: batas `Performance_Level` (66 dan 69) berasal dari tertil seluruh data pada Tugas 2; karena berupa dua bilangan bulat tetap, dampaknya terhadap kebocoran dinilai dapat diabaikan, tetapi dicatat sebagai keterbatasan.

### Pelatihan, tuning, dan evaluasi

*Hyperparameter* Random Forest dipilih dengan *grid search* pada *validation* (`max_depth` ∈ {10, tanpa batas}, `min_samples_leaf` ∈ {1, 2, 5, 10}, `max_features` ∈ {0,15; 0,25; 0,33; 0,6}, 200 pohon; 32 kombinasi) berdasarkan RMSE terendah. Kombinasi terpilih: `max_depth` = tanpa batas, `min_samples_leaf` = 2, `max_features` = 0,33; model akhir memakai 500 pohon. Untuk klasifikasi, kombinasi dipilih berdasarkan *macro-F1* validation. Metrik regresi adalah RMSE, MAE, dan R². Ketidakpastian pada *test* dinyatakan dengan *bootstrap* 2.000 resampel (persentil 95%), dan kestabilan dinilai dengan validasi silang 5-lipatan × 3 ulangan pada data *development* (*train + validation*) serta 30 *seed* pembagian data yang berbeda. Metrik klasifikasi adalah akurasi, *macro-F1*, *balanced accuracy*, *recall* per kelas, dan proporsi kesalahan dua tingkat (Rendah ↔ Tinggi). Seluruh eksperimen memakai Python 3.12.3, scikit-learn 1.9.1 (Pedregosa dkk., 2011), dan *seed* tunggal 42.

### Analisis galat, kontribusi faktor, sensitivitas, dan fairness

*Error analysis* memeriksa residual (uji Breusch–Pagan dan bentuk sebaran), penguraian galat, dan galat per segmen. Analisis per segmen memakai prediksi *out-of-fold* (5-lipatan) atas seluruh 6.607 baris agar tiap segmen cukup besar. Kontribusi faktor dinilai dengan *permutation importance* pada *test* (30 pengacakan; per fitur dan per dimensi), koefisien terstandar linear, dan ablasi dimensi. Karena impuritas Random Forest bias terhadap variabel dengan banyak nilai (Strobl dkk., 2007), importance bawaan hanya dipakai sebagai pembanding. Sensitivitas diuji terhadap keputusan *cleaning* dan atribut sensitif. Evaluasi *fairness* memakai *equal opportunity* (selisih TPR kelas Rendah antarkelompok; Hardt dkk., 2016), selisih laju prediksi, dan bias rata-rata regresi per kelompok dengan CI *bootstrap*. Pengelompokan memakai K-Means pada 13 fitur numerik dan ordinal terstandar, dengan k dipilih dari *silhouette* (Rousseeuw, 1987) dan dibandingkan dengan data yang kolomnya diacak independen sebagai pembanding nol.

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

![Metrik regresi pada data test dengan CI 95% bootstrap.](figures/fig12_metrik_regresi_ci.png){width=92%}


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

![Matriks konfusi pada data test (angka = jumlah siswa; warna = proporsi per kelas aktual).](figures/fig13_confusion_klasifikasi.png){width=78%}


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

![Kiri: MAE per segmen. Kanan: rata-rata residual model linear per oktil pada baris normal (tidak ada pola kelengkungan).](figures/fig15_error_segmen.png){width=100%}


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

![Kontribusi per dimensi faktor.](figures/fig17_dimensi.png){width=88%}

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

![R² test sangat bergantung pada jumlah baris anomali di test (30 seed), sedangkan MAE jauh lebih stabil.](figures/fig18_sensitivitas_seed.png){width=88%}

### Pengelompokan siswa (K-Means)

Pemilihan k berdasarkan *silhouette* menghasilkan k = 2, tetapi nilainya hanya 0,062, tidak lebih baik daripada data yang kolomnya diacak independen (0,068), sehingga **tidak ada struktur klaster alami**. Klaster yang terbentuk hanya membelah siswa menurut `Parental_Education_Level` (rata-rata terstandar 0,89 vs -0,90), tidak stabil (ARI antar-seed 0,44; antar-subsampel 0,35), dan hampir tidak berkaitan dengan skor (η² = 0,0047 pada *test*). Sebagai perbandingan, segmen 2×2 berdasarkan median `Hours_Studied` dan `Attendance` (Tugas 2) menjelaskan η² = 0,349 dari varians skor. Jawaban atas pertanyaan analitik 4: pengelompokan yang bermakna terhadap kinerja tidak muncul dari K-Means; pembedaan siswa lebih berguna bila didasarkan langsung pada kehadiran dan jam belajar.

![K-Means: pemilihan k dibandingkan data teracak (kiri), profil klaster (tengah), dan Exam_Score per klaster pada test (kanan).](figures/fig19_klaster.png){width=100%}

