"""Membangun kamus data (CSV + Markdown) dari data mentah dan metadata terkelola."""
import pandas as pd

from config import RAW, ROOT, TARGET

raw = pd.read_csv(RAW)
M = {  # variabel: (tipe statistik, satuan, kategori/rentang, peran, dimensi, deskripsi)
    "Hours_Studied": ("Numerik diskret", "jam/minggu", "", "Prediktor", "Individual", "Jam belajar per minggu"),
    "Attendance": ("Numerik diskret", "%", "", "Prediktor", "Individual", "Persentase kehadiran kelas"),
    "Parental_Involvement": ("Ordinal", "-", "Low < Medium < High", "Prediktor", "Keluarga", "Keterlibatan orang tua"),
    "Access_to_Resources": ("Ordinal", "-", "Low < Medium < High", "Prediktor", "Keluarga", "Ketersediaan sumber belajar"),
    "Extracurricular_Activities": ("Biner", "-", "No, Yes", "Prediktor", "Individual", "Ikut kegiatan ekstrakurikuler"),
    "Sleep_Hours": ("Numerik diskret", "jam/malam", "", "Prediktor", "Individual", "Rata-rata jam tidur"),
    "Previous_Scores": ("Numerik diskret", "skor 0-100", "", "Prediktor", "Individual", "Skor ujian sebelumnya"),
    "Motivation_Level": ("Ordinal", "-", "Low < Medium < High", "Prediktor", "Individual", "Tingkat motivasi (persepsional)"),
    "Internet_Access": ("Biner", "-", "No, Yes", "Prediktor", "Keluarga", "Akses internet"),
    "Tutoring_Sessions": ("Numerik diskret", "sesi/bulan", "", "Prediktor", "Individual", "Jumlah sesi bimbingan"),
    "Family_Income": ("Ordinal", "-", "Low < Medium < High", "Prediktor", "Keluarga", "Tingkat pendapatan keluarga"),
    "Teacher_Quality": ("Ordinal", "-", "Low < Medium < High", "Prediktor", "Sekolah", "Kualitas pengajaran guru"),
    "School_Type": ("Biner", "-", "Public, Private", "Prediktor", "Sekolah", "Jenis sekolah"),
    "Peer_Influence": ("Nominal", "-", "Negative, Neutral, Positive", "Prediktor", "Sekolah", "Pengaruh teman sebaya"),
    "Physical_Activity": ("Numerik diskret", "jam/minggu", "", "Prediktor", "Individual", "Aktivitas fisik"),
    "Learning_Disabilities": ("Biner", "-", "No, Yes", "Prediktor", "Individual", "Kesulitan belajar"),
    "Parental_Education_Level": ("Ordinal", "-", "High School < College < Postgraduate", "Prediktor", "Keluarga", "Pendidikan tertinggi orang tua"),
    "Distance_from_Home": ("Ordinal", "-", "Near < Moderate < Far", "Prediktor", "Sekolah", "Jarak rumah ke sekolah"),
    "Gender": ("Biner", "-", "Female, Male", "Prediktor", "Individual", "Jenis kelamin"),
    "Exam_Score": ("Numerik diskret", "skor 0-100", "", "TARGET", "-", "Skor ujian akhir"),
}
rows = []
for c in raw.columns:
    t, u, k, p, d, desc = M[c]
    s = raw[c]
    rng = f"{s.min()} - {s.max()}" if pd.api.types.is_numeric_dtype(s) else k
    rows.append({"variabel": c, "tipe_data_csv": "integer" if pd.api.types.is_integer_dtype(s) else "string",
                 "tipe_statistik": t, "satuan": u, "rentang_atau_kategori": rng, "peran": p,
                 "dimensi": d, "n_missing": int(s.isna().sum()), "pct_missing": round(100 * s.isna().mean(), 2),
                 "n_unik": int(s.nunique()), "deskripsi": desc})
dd = pd.DataFrame(rows)
dd.to_csv(ROOT / "docs" / "data_dictionary.csv", index=False)

meta = """# Kamus Data - Student Performance Factors

- **Grain**: satu baris = satu siswa pada satu waktu (cross-sectional).
- **Kunci alami**: tidak ada. Kunci pengganti `student_id` (S0001..S6607) dibuat pada data terolah berdasarkan urutan baris mentah.
- **Target**: `Exam_Score` (skor ujian akhir, bilangan bulat; rentang teramati 55-101, dibatasi 100 pada data terolah).
- **Missing value**: hanya pada `Teacher_Quality` (78), `Parental_Education_Level` (90), `Distance_from_Home` (67). Total 229 baris (3,47%) memiliki minimal satu nilai kosong.

"""
meta += dd.to_markdown(index=False) if hasattr(dd, "to_markdown") else dd.to_string(index=False)
(ROOT / "docs" / "data_dictionary.md").write_text(meta, encoding="utf-8")
print(dd[["variabel", "tipe_statistik", "satuan", "rentang_atau_kategori", "n_missing"]].to_string(index=False))
