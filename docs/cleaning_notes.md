# Catatan Cleaning

Dihasilkan otomatis oleh `src/03_clean.py`; rincian di `tables/cleaning_log.csv`.

| langkah                             | aksi                                                                                  |   baris_terdampak | alasan                                                                                                 |
|:------------------------------------|:--------------------------------------------------------------------------------------|------------------:|:-------------------------------------------------------------------------------------------------------|
| C1 Kunci pengganti                  | Tambah student_id (S0001..S6607) menurut urutan baris mentah                          |              6607 | Tidak ada kunci alami; diperlukan untuk penelusuran baris                                              |
| C2 Normalisasi teks                 | Hapus spasi tepi pada kolom kategorikal                                               |                 0 | Profiling: 0 inkonsistensi; langkah dipertahankan agar pipeline tahan perubahan                        |
| C3 Duplikasi                        | Hapus baris duplikat penuh                                                            |                 0 | Profiling: 0 duplikat                                                                                  |
| C4 Validasi label                   | Exam_Score > 100 diubah menjadi 100 dan diberi penanda score_capped=1                 |                 1 | Skor ujian tidak mungkin melebihi 100; satu baris (S1526) bernilai 101                                 |
| C4 Validasi rentang                 | Cek 6 kolom numerik terhadap batas fisik/skala                                        |                 0 | Tidak ada nilai di luar rentang logis selain Exam_Score                                                |
| C5 Missing Teacher_Quality          | Imputasi modus ('Medium') + kolom Teacher_Quality_was_missing                         |                78 | Missing 1-1,4%; skor tidak berbeda nyata (uji Mann-Whitney, p>0,05) sehingga mendekati acak            |
| C5 Missing Parental_Education_Level | Imputasi modus ('High School') + kolom Parental_Education_Level_was_missing           |                90 | Missing 1-1,4%; skor tidak berbeda nyata (uji Mann-Whitney, p>0,05) sehingga mendekati acak            |
| C5 Missing Distance_from_Home       | Imputasi modus ('Near') + kolom Distance_from_Home_was_missing                        |                67 | Missing 1-1,4%; skor tidak berbeda nyata (uji Mann-Whitney, p>0,05) sehingga mendekati acak            |
| C6 Outlier Hours_Studied            | Penanda Hours_Studied_outlier (aturan IQR 1,5x); nilai dipertahankan                  |                43 | Nilai plausibel secara substantif (bukan galat input)                                                  |
| C6 Outlier Tutoring_Sessions        | Penanda Tutoring_Sessions_outlier (aturan IQR 1,5x); nilai dipertahankan              |               430 | Nilai plausibel secara substantif (bukan galat input)                                                  |
| C7 Label klasifikasi                | Performance_Level dari tertil Exam_Score (batas 66 dan 69)                            |              6607 | Mendukung pendekatan klasifikasi pada judul penelitian                                                 |
| T1 Pengodean                        | Ordinal -> 0/1/2; biner -> 0/1; Peer_Influence one-hot (acuan Negative)               |              6607 | Siap untuk regresi/Random Forest; skala numerik belum distandarkan (dilakukan di dalam pipeline model) |
| I1 Integrasi                        | Tidak diperlukan: hanya satu sumber (satu CSV). Hanya ditambahkan metadata kamus data |                 0 | Tidak ada kunci untuk join; dicatat agar transparan                                                    |

## Keputusan utama
- Nilai kosong (229 baris, 3,47%) diimputasi modus + kolom penanda `*_was_missing`; baris tidak dibuang.
- `Exam_Score` = 101 (S1526) dibatasi menjadi 100 dan ditandai `score_capped=1`.
- Outlier `Hours_Studied` dan `Tutoring_Sessions` dipertahankan dan ditandai.
- Normalisasi/standardisasi ditunda sampai di dalam pipeline model (setelah split latih-uji).
- Tidak ada integrasi antartabel karena hanya ada satu sumber.
