"""Menyusun dokumen Tugas 4: artikel jurnal (sumber + PDF), refleksi, slide presentasi.
Laporan uji reproduksibilitas disusun oleh 17_build_repro.py."""
import re
import pandas as pd
from docs_common import *
import docs_sections as S

ART = ROOT / "article"; ART.mkdir(exist_ok=True)
T4 = ROOT / "docs" / "milestones" / "tugas-4"; T4.mkdir(parents=True, exist_ok=True)
PRES = ROOT / "presentation"; PRES.mkdir(exist_ok=True)
FILE = f"{NIM}_{NAMA.replace(' ', '_')}_Kelompok{KEL}"
sha = P["versi_data_sha256_raw"]
LRm, RFm = mt.loc[S.LR], mt.loc[S.RF]
keep = ("fig11", "fig14", "fig16", "fig20")  # figur yang dipertahankan pada artikel
def trim_figs(t): return "".join(l for l in t.splitlines(True) if not (l.startswith("![") and not any(k in l for k in keep)))
def trim_t11(t):
    a, b = t.index("**Tabel 11.**"), t.index("**Risiko residual secara keseluruhan.**"); return t[:a] + "Register risiko lengkap (Tabel 11 pada laporan Tugas 3) tersedia pada `docs/milestones/tugas-3/penilaian_risiko.md`.\n\n" + t[b:]

abstrak = (f"Penelitian ini menguji faktor-faktor yang berasosiasi dengan skor ujian siswa pada dataset publik *Student Performance Factors* (6.607 siswa, 19 prediktor, lisensi CC0) "
           f"dengan pendekatan regresi, klasifikasi, dan pengelompokan, serta menilai risiko bias dan penyalahgunaannya. Data dibagi menjadi *train*, *validation*, dan *test* (70/15/15) dengan *seed* tetap; model dibandingkan dengan baseline regresi linear. "
           f"Regresi linear mengungguli Random Forest pada data *test* (MAE {f(LRm.MAE,2)} vs {f(RFm.MAE,2)} poin; RMSE {f(LRm.RMSE,2)} vs {f(RFm.RMSE,2)}; selisih RMSE berpasangan {f(pair.delta_RMSE_RF_minus_LR,2)} {rng(pair.ci_lo,pair.ci_hi,2)}), "
           f"karena hubungan fitur dan skor hampir sepenuhnya linear dan aditif. Analisis galat menemukan {S.n_an} siswa ({pc(S.anr.persen,2)}) dengan skor +{f(S.anr.residual_min,0)} hingga +{f(S.anr.residual_maks,0)} poin di atas prediksi yang tidak dapat dijelaskan oleh fitur mana pun; kelompok ini menyumbang "
           f"{pc(dec.loc[S.LR,'persen_SSE_dari_anomali'],0)} galat kuadrat *test* dan membuat R² tidak stabil ({f(mv.loc[S.LR,'R2'],2)} pada *validation*, {f(LRm.R2,2)} pada *test*). Kehadiran dan jam belajar mendominasi kontribusi prediktif; dimensi individual (R² {f(dm.loc['Individual/akademik','ablasi_LR_R2'],2)}) jauh melampaui dimensi keluarga ({f(dm.loc['Keluarga/sosial-ekonomi','ablasi_LR_R2'],2)}) dan sekolah ({f(dm.loc['Sekolah/lingkungan','ablasi_LR_R2'],3)}), dan K-Means tidak menemukan klaster alami. "
           f"Penilaian risiko menunjukkan bahwa membuang atribut sensitif memperburuk keadilan klasifikasi dan bahwa Random Forest memprediksi skor siswa rentan terlalu tinggi. Karena data kemungkinan sintetis, seluruh temuan dibaca sebagai asosiasi pada dataset ini, bukan sebab-akibat atau generalisasi populasi.")

art = f"""---
title: "Analisis Faktor-Faktor yang Memengaruhi Performa Akademik Siswa Menggunakan Pendekatan Regresi dan Klasifikasi pada Dataset Student Performance Factors"
author: "Muhamad Fahri Ilham dan Ayyubi Wibowo Sentosa"
date: "Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang, Karawang, Indonesia --- November 2026"
---

**Abstrak.** {abstrak}

**Kata kunci:** performa akademik; regresi linear; random forest; data sintetis; fairness; reproduksibilitas

## 1. Pendahuluan

Performa akademik siswa merupakan indikator utama keberhasilan pendidikan, tetapi tidak ditentukan oleh kemampuan kognitif semata. Tinjauan sistematis atas literatur 2000 sampai 2024 mengelompokkan determinannya ke dalam faktor individual, keluarga, sekolah, dan sosial (Long & Chen, 2025). Kompleksitas keterkaitan antarfaktor menyulitkan sekolah dan pembuat kebijakan merancang intervensi yang tepat sasaran tanpa pemahaman kuantitatif tentang faktor yang paling besar kontribusinya.

Ketersediaan data pendidikan terbuka memungkinkan pendekatan berbasis data, tetapi menimbulkan dua persoalan metodologis. Pertama, metrik agregat seperti R² dapat menyesatkan bila sebagian kecil pengamatan tidak mengikuti pola umum. Kedua, model yang dipakai untuk menandai siswa membawa risiko bias terhadap kelompok rentan, yang masih kurang terstudi untuk status sosial-ekonomi dan disabilitas (Baker & Hawn, 2022). Penelitian ini menjawab keduanya pada dataset publik *Student Performance Factors* (Lainguyn123, 2026) dengan protokol evaluasi yang dapat direproduksi.

Pertanyaan penelitian: (1) faktor apa yang berkorelasi paling kuat dengan skor ujian; (2) seberapa besar faktor sosial-ekonomi dibandingkan faktor individual; (3) seberapa akurat model regresi memprediksi skor ujian dan model mana yang paling sesuai; dan (4) apakah terdapat pengelompokan siswa dengan pola performa berbeda. Tujuan tambahan adalah menilai risiko privasi, bias, dan penyalahgunaan model. Kontribusi: (a) perbandingan baseline linear, model robust, dan Random Forest dengan CI dan uji kestabilan; (b) identifikasi dan karakterisasi {S.n_an} skor anomali yang tidak dapat dijelaskan fitur; (c) audit *fairness* yang menunjukkan bahwa membuang atribut sensitif tidak otomatis lebih adil; dan (d) seluruh data, kode, dan tabel tersedia untuk direproduksi.

## 2. Tinjauan Pustaka

**Faktor individual.** Motivasi, efikasi diri, kecemasan ujian, usia, dan gender konsisten dikaitkan dengan performa akademik (Long & Chen, 2025). Di antara perilaku belajar, kehadiran kelas menonjol: meta-analisis Credé dkk. (2010) pada mahasiswa menemukan korelasi kehadiran dengan nilai kelas ρ = 0,44 (69 sampel, N = 21.195).

**Faktor keluarga dan sosial-ekonomi.** Pendidikan, pendapatan, dan keterlibatan orang tua merupakan determinan penting (Long & Chen, 2025). Meta-analisis Sirin (2005) atas 74 sampel independen (101.157 siswa) menemukan hubungan sedang hingga kuat antara status sosial-ekonomi dan capaian akademik, dengan kekuatan yang bergantung pada unit analisis, sumber data, dan jenis ukuran.

**Faktor sekolah.** Kualifikasi guru dan mutu pengajaran berkontribusi pada variasi capaian (Long & Chen, 2025). Dengan data TIMSS selama dua puluh tahun, Glassow dan Jerrim (2022) menelaah apakah siswa dari latar sosial-ekonomi berbeda memperoleh akses yang tidak setara terhadap guru berkualifikasi lintas negara, sehingga faktor sekolah dan faktor sosial-ekonomi saling terkait.

**Prediksi dengan data mining.** Cortez dan Silva (2008) memprediksi capaian siswa dua sekolah menengah Portugal dan melaporkan bahwa akurasi yang baik tercapai bila nilai periode sebelumnya tersedia, dengan faktor lain seperti absensi serta pendidikan dan pekerjaan orang tua tetap relevan. Hutan acak (Breiman, 2001) lazim dipakai untuk tugas semacam ini, tetapi importance berbasis impuritas dapat bias (Strobl dkk., 2007), sehingga *permutation importance* lebih dianjurkan.

**Bias algoritmik di pendidikan.** Baker dan Hawn (2022) merangkum bahwa bias algoritmik pendidikan paling banyak dipelajari untuk ras, gender, dan kebangsaan, sedangkan status sosial-ekonomi dan disabilitas kurang terstudi. Kriteria *equality of opportunity* (Hardt dkk., 2016) mensyaratkan tingkat positif benar yang setara antarkelompok dan relevan untuk model yang menandai siswa memerlukan dukungan.

**Posisi penelitian.** Penelitian ini menerapkan pendekatan analisis data kuantitatif pada kerangka determinan di atas dengan dua penekanan yang jarang digabungkan: diagnosis keandalan metrik (bagaimana pengamatan anomali membentuk R²) dan audit *fairness* atas atribut kerentanan. Data bersifat sintetis menurut indikasi kami (lihat Bagian 3), sehingga kontribusi terutama bersifat metodologis dan bukan substantif tentang populasi siswa.

## 3. Metode Penelitian

### Data

Dataset *Student Performance Factors* diunggah pengguna lainguyn123 pada Kaggle dengan lisensi CC0 1.0 Universal (diakses 6 September 2026; checksum SHA-256 diverifikasi ulang 16 November 2026: `{sha}`). Dataset berisi 6.607 siswa dan 20 atribut pada satu waktu (*cross-sectional*; satu baris satu siswa): 19 prediktor yang mencakup dimensi individual (jam belajar, kehadiran, skor sebelumnya, motivasi, tidur, aktivitas fisik, bimbingan belajar, ekstrakurikuler, kesulitan belajar, jenis kelamin), keluarga (keterlibatan dan pendidikan orang tua, pendapatan, akses sumber belajar dan internet), serta sekolah dan lingkungan (kualitas guru, jenis sekolah, jarak ke sekolah, pengaruh teman sebaya), dan satu target, `Exam_Score`. Penerbit tidak menjelaskan metode pengumpulan, periode, maupun wilayah. Pemeriksaan kami (korelasi antarprediktor |ρ| ≤ 0,03; sebaran seragam pada kehadiran dan skor sebelumnya) mengarah pada kemungkinan data sintetis; karena itu hasil dibaca sebagai gambaran hubungan pada dataset ini, bukan populasi tertentu.

### Persiapan data

Seluruh persiapan dilakukan dengan skrip yang dapat dijalankan ulang tanpa mengubah berkas mentah. Pemeriksaan kualitas tidak menemukan duplikat maupun inkonsistensi kategori. Nilai kosong terdapat pada tiga atribut kategorikal (229 baris, 3,47%) dan, karena skor kelompok kosong tidak berbeda nyata dari kelompok terisi (uji Mann–Whitney, p > 0,05), diimputasi dengan modus disertai kolom penanda. Satu skor bernilai 101 melampaui skala dan dibatasi menjadi 100 dengan penanda. *Outlier* jam belajar dan sesi bimbingan dipertahankan karena masuk akal secara substantif. Variabel ordinal dikodekan menurut urutan alaminya, variabel biner 0/1, dan pengaruh teman sebaya secara *one-hot*; standardisasi dilakukan di dalam *pipeline* model untuk mencegah kebocoran.
{S.sec_metode()}
## 4. Hasil

### Gambaran data (EDA)

Pada analisis eksploratif, `Attendance` (ρ = 0,67) dan `Hours_Studied` (ρ = 0,48) memiliki hubungan terkuat dengan `Exam_Score`, diikuti `Previous_Scores`, `Access_to_Resources`, `Parental_Involvement`, dan `Tutoring_Sessions` (ρ 0,16--0,19). Prediktor hampir tidak saling berkorelasi (|ρ| ≤ 0,03) sehingga multikolinearitas bukan masalah. Dimensi individual menjelaskan R² validasi silang 0,625, jauh di atas dimensi keluarga (0,077) dan sekolah (0,023). Sekitar 98% skor berada pada rentang 60--75.
{trim_figs(S.sec_hasil_regresi())}{trim_figs(S.sec_hasil_klasifikasi())}{trim_figs(S.sec_hasil_error())}{trim_figs(S.sec_hasil_faktor())}{trim_figs(S.sec_hasil_sens())}
## 5. Pembahasan

**Hubungan linear dan aditif.** Keunggulan baseline linear atas Random Forest, MAE pada baris non-anomali yang hanya sedikit di atas galat pembulatan skor bilangan bulat, dan tidak adanya pola kelengkungan pada residual menunjukkan bahwa pada data ini skor dihasilkan hampir sepenuhnya oleh kombinasi linear fitur. Model nonlinear fleksibel tidak memberi manfaat tambahan, dan pada praktiknya malah kehilangan presisi. Pelajaran metodologisnya: baseline sederhana harus selalu dikalahkan secara berpasangan dengan CI sebelum model kompleks dipilih.

**Keandalan metrik.** Angka R² berpindah dari {f(mv.loc[S.LR,'R2'],2)} ke {f(LRm.R2,2)} untuk model yang sama hanya karena {int(dec.loc[S.LR,'n_anomali_test'])} siswa anomali jatuh ke *test*; pada 30 *seed* berbeda korelasi antara jumlah anomali dan R² mencapai {f(ssc,2)}. Studi yang hanya melaporkan satu angka R² dari satu pembagian data dapat salah menilai kualitas model. Kami merekomendasikan pelaporan MAE dan median galat, interval *bootstrap*, dan uji beberapa *seed*, serta penguraian galat yang memisahkan pengamatan di luar pola.

**Implikasi untuk sekolah.** Kehadiran dan jam belajar adalah sinyal prediktif terkuat sehingga berguna sebagai indikator pemantauan dini, tetapi tidak boleh ditafsirkan kausal: dataset observasional ini tidak mendukung klaim bahwa memperbanyak kehadiran atau jam belajar akan menaikkan skor sebesar koefisien model. Faktor keluarga memiliki kontribusi kecil namun nyata, dan atribut seperti kesulitan belajar dan akses internet penting untuk audit kesetaraan walau kecil kontribusinya terhadap akurasi.
{S.sec_perbandingan().replace('### Perbandingan dengan teori dan penelitian terdahulu', '### Perbandingan dengan penelitian terdahulu')}
{trim_figs(trim_t11(S.sec_risiko()))}{S.sec_keputusan()}
## 6. Kesimpulan

1. **Faktor terkuat.** `Attendance` dan `Hours_Studied` mendominasi (ΔR² *permutation* {f(imp.iloc[0].perm_LR_dR2,2)} dan {f(imp.iloc[1].perm_LR_dR2,2)}; koefisien terstandar +{f(imp.iloc[0].beta_std,2)} dan +{f(imp.iloc[1].beta_std,2)} poin per SD); faktor lain memberi kontribusi satu orde lebih kecil.
2. **Sosial-ekonomi vs individual.** Dimensi individual (R² *test* {f(dm.loc['Individual/akademik','ablasi_LR_R2'],2)}) jauh melampaui keluarga/sosial-ekonomi ({f(dm.loc['Keluarga/sosial-ekonomi','ablasi_LR_R2'],2)}) dan sekolah/lingkungan ({f(dm.loc['Sekolah/lingkungan','ablasi_LR_R2'],3)}); pada data ini pengaruh sosial-ekonomi jauh lebih lemah daripada yang dilaporkan literatur.
3. **Akurasi model.** Regresi linear paling sesuai: MAE {f(LRm.MAE,2)} poin ({rng(LRm.MAE_lo, LRm.MAE_hi,2)}), melampaui Random Forest. R² ({f(LRm.R2,2)} pada *test*) tidak stabil karena {S.n_an} skor anomali yang tak dapat diprediksi; klasifikasi tiga tingkat mencapai akurasi {f(cls.loc['Regresi logistik (baseline)','Akurasi'],2)}.
4. **Pengelompokan.** K-Means tidak menemukan klaster alami (*silhouette* {f(kc.silhouette,3)} setara data teracak {f(kc.silhouette_null,3)}); segmentasi sederhana berdasarkan kehadiran dan jam belajar lebih informatif.
5. **Risiko.** Model linear tidak menunjukkan bias signifikan antarkelompok dan menandai siswa Rendah dengan *recall* ≥ {f(fcls[fcls.model==S.LOGI].TPR_Rendah.min(),2)} di semua kelompok; membuang `Learning_Disabilities` dan `Family_Income` justru memperbesar kesenjangan TPR (dari {f(S.fg(S.LOGI,'Learning_Disabilities','gap_TPR_Rendah'),3)} menjadi {f(S.fg(S.LOGI3,'Learning_Disabilities','gap_TPR_Rendah'),3)}).

Saran: penelitian lanjutan sebaiknya memakai data pendidikan nyata dengan identitas sekolah dan pengukuran longitudinal untuk menguji efek kausal, serta mengaudit model terhadap kelompok yang lebih luas.

## Deklarasi

**Kontribusi penulis.** Muhamad Fahri Ilham: konseptualisasi, akuisisi dan kurasi data, profiling, *cleaning*, EDA, dan perangkat lunak *pipeline* data. Ayyubi Wibowo Sentosa: metodologi pemodelan, analisis formal dan validasi, penilaian risiko, visualisasi hasil model, dan penulisan naskah. Kedua penulis menelaah dan menyunting naskah akhir.

**Pendanaan.** Penelitian ini tidak menerima pendanaan eksternal.

**Konflik kepentingan.** Penulis menyatakan tidak ada konflik kepentingan.

**Etika.** Penelitian memakai dataset publik berlisensi CC0 yang tidak memuat nama, alamat, atau ID asli; tidak ada subjek manusia yang dilibatkan secara langsung. Risiko privasi kombinasi atribut dinilai pada Bagian 5.

**Penggunaan alat bantu AI.** Asisten AI (Claude, Anthropic) digunakan untuk membantu penyusunan kode analisis, draf naskah, dan penyuntingan. Seluruh hasil dihasilkan dari kode pada repositori dan penulis bertanggung jawab penuh atas isi naskah.

**Ketersediaan data dan kode.** Data mentah, data terolah, kode, tabel, dan gambar tersedia pada {REPO} (rilis `final`: {URL_FINAL}). Kode dan dokumen berlisensi MIT; dataset tetap CC0 1.0. Perintah reproduksi: `bash run_all.sh` (lihat README). Checksum data mentah: `{sha}`.

## Daftar Pustaka
{S.REFS}"""
(ART / "artikel.md").write_text(art, encoding="utf-8")
pandoc(ART / "artikel.md", ART / f"ArtikelFinal_{FILE}.pdf")
print("artikel selesai")
