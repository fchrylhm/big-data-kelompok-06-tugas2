# Kamus Data - Student Performance Factors

- **Grain**: satu baris = satu siswa pada satu waktu (cross-sectional).
- **Kunci alami**: tidak ada. Kunci pengganti `student_id` (S0001..S6607) dibuat pada data terolah berdasarkan urutan baris mentah.
- **Target**: `Exam_Score` (skor ujian akhir, bilangan bulat; rentang teramati 55-101, dibatasi 100 pada data terolah).
- **Missing value**: hanya pada `Teacher_Quality` (78), `Parental_Education_Level` (90), `Distance_from_Home` (67). Total 229 baris (3,47%) memiliki minimal satu nilai kosong.

| variabel                   | tipe_data_csv   | tipe_statistik   | satuan     | rentang_atau_kategori                | peran     | dimensi    |   n_missing |   pct_missing |   n_unik | deskripsi                       |
|:---------------------------|:----------------|:-----------------|:-----------|:-------------------------------------|:----------|:-----------|------------:|--------------:|---------:|:--------------------------------|
| Hours_Studied              | integer         | Numerik diskret  | jam/minggu | 1 - 44                               | Prediktor | Individual |           0 |          0    |       41 | Jam belajar per minggu          |
| Attendance                 | integer         | Numerik diskret  | %          | 60 - 100                             | Prediktor | Individual |           0 |          0    |       41 | Persentase kehadiran kelas      |
| Parental_Involvement       | string          | Ordinal          | -          | Low < Medium < High                  | Prediktor | Keluarga   |           0 |          0    |        3 | Keterlibatan orang tua          |
| Access_to_Resources        | string          | Ordinal          | -          | Low < Medium < High                  | Prediktor | Keluarga   |           0 |          0    |        3 | Ketersediaan sumber belajar     |
| Extracurricular_Activities | string          | Biner            | -          | No, Yes                              | Prediktor | Individual |           0 |          0    |        2 | Ikut kegiatan ekstrakurikuler   |
| Sleep_Hours                | integer         | Numerik diskret  | jam/malam  | 4 - 10                               | Prediktor | Individual |           0 |          0    |        7 | Rata-rata jam tidur             |
| Previous_Scores            | integer         | Numerik diskret  | skor 0-100 | 50 - 100                             | Prediktor | Individual |           0 |          0    |       51 | Skor ujian sebelumnya           |
| Motivation_Level           | string          | Ordinal          | -          | Low < Medium < High                  | Prediktor | Individual |           0 |          0    |        3 | Tingkat motivasi (persepsional) |
| Internet_Access            | string          | Biner            | -          | No, Yes                              | Prediktor | Keluarga   |           0 |          0    |        2 | Akses internet                  |
| Tutoring_Sessions          | integer         | Numerik diskret  | sesi/bulan | 0 - 8                                | Prediktor | Individual |           0 |          0    |        9 | Jumlah sesi bimbingan           |
| Family_Income              | string          | Ordinal          | -          | Low < Medium < High                  | Prediktor | Keluarga   |           0 |          0    |        3 | Tingkat pendapatan keluarga     |
| Teacher_Quality            | string          | Ordinal          | -          | Low < Medium < High                  | Prediktor | Sekolah    |          78 |          1.18 |        3 | Kualitas pengajaran guru        |
| School_Type                | string          | Biner            | -          | Public, Private                      | Prediktor | Sekolah    |           0 |          0    |        2 | Jenis sekolah                   |
| Peer_Influence             | string          | Nominal          | -          | Negative, Neutral, Positive          | Prediktor | Sekolah    |           0 |          0    |        3 | Pengaruh teman sebaya           |
| Physical_Activity          | integer         | Numerik diskret  | jam/minggu | 0 - 6                                | Prediktor | Individual |           0 |          0    |        7 | Aktivitas fisik                 |
| Learning_Disabilities      | string          | Biner            | -          | No, Yes                              | Prediktor | Individual |           0 |          0    |        2 | Kesulitan belajar               |
| Parental_Education_Level   | string          | Ordinal          | -          | High School < College < Postgraduate | Prediktor | Keluarga   |          90 |          1.36 |        3 | Pendidikan tertinggi orang tua  |
| Distance_from_Home         | string          | Ordinal          | -          | Near < Moderate < Far                | Prediktor | Sekolah    |          67 |          1.01 |        3 | Jarak rumah ke sekolah          |
| Gender                     | string          | Biner            | -          | Female, Male                         | Prediktor | Individual |           0 |          0    |        2 | Jenis kelamin                   |
| Exam_Score                 | integer         | Numerik diskret  | skor 0-100 | 55 - 101                             | TARGET    | -          |           0 |          0    |       45 | Skor ujian akhir                |