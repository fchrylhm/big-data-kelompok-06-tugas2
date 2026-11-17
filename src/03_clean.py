"""Cleaning, integrasi, dan transformasi: data/raw -> data/processed.

Semua perubahan dilakukan lewat kode ini; data mentah tidak pernah diedit.
Keluaran:
  data/processed/student_performance_clean.csv        (label asli, + penanda)
  data/processed/student_performance_model_ready.csv  (terkodekan untuk pemodelan)
  tables/cleaning_log.csv
"""
import pandas as pd

from config import (BINARY, CLEAN, COLS_WITH_NA, MODEL, NOMINAL, ORDINAL, RAW, TAB, TARGET,
                    VALID_RANGE)

log = []


def step(nama, aksi, n, alasan):
    log.append({"langkah": nama, "aksi": aksi, "baris_terdampak": int(n), "alasan": alasan})


raw = pd.read_csv(RAW)
df = raw.copy()
n0 = len(df)

# C1. Kunci pengganti: dataset tidak punya ID siswa. Urutan baris data mentah dipakai sebagai kunci.
df.insert(0, "student_id", [f"S{i + 1:04d}" for i in range(len(df))])
step("C1 Kunci pengganti", "Tambah student_id (S0001..S6607) menurut urutan baris mentah", n0,
     "Tidak ada kunci alami; diperlukan untuk penelusuran baris")

# C2. Normalisasi teks kategori (aman bila versi data berubah)
for c in list(ORDINAL) + list(BINARY) + list(NOMINAL):
    df[c] = df[c].astype("string").str.strip()
step("C2 Normalisasi teks", "Hapus spasi tepi pada kolom kategorikal", 0,
     "Profiling: 0 inkonsistensi; langkah dipertahankan agar pipeline tahan perubahan")

# C3. Duplikasi
dup = df.duplicated(subset=[c for c in df.columns if c != "student_id"]).sum()
df = df.drop_duplicates(subset=[c for c in df.columns if c != "student_id"])
step("C3 Duplikasi", "Hapus baris duplikat penuh", dup, "Profiling: 0 duplikat")

# C4. Validasi rentang logis & koreksi label
for c, (lo, hi) in VALID_RANGE.items():
    bad = ((df[c] < lo) | (df[c] > hi))
    if c == TARGET:
        df["score_capped"] = bad.astype(int)
        df.loc[df[c] > hi, c] = hi
        step("C4 Validasi label", f"Exam_Score > {hi} diubah menjadi {hi} dan diberi penanda score_capped=1",
             bad.sum(), "Skor ujian tidak mungkin melebihi 100; satu baris (S1526) bernilai 101")
    elif bad.any():
        raise ValueError(f"{c}: {bad.sum()} nilai di luar rentang logis")
step("C4 Validasi rentang", "Cek 6 kolom numerik terhadap batas fisik/skala", 0,
     "Tidak ada nilai di luar rentang logis selain Exam_Score")

# C5. Missing value: imputasi modus + penanda (tidak dibuang agar 229 baris tetap terpakai)
for c in COLS_WITH_NA:
    flag = df[c].isna()
    df[f"{c}_was_missing"] = flag.astype(int)
    mode = df[c].mode(dropna=True)[0]
    df[c] = df[c].fillna(mode)
    step(f"C5 Missing {c}", f"Imputasi modus ('{mode}') + kolom {c}_was_missing", flag.sum(),
         "Missing 1-1,4%; skor tidak berbeda nyata (uji Mann-Whitney, p>0,05) sehingga mendekati acak")

# C6. Outlier: ditandai, tidak dibuang
for c, lim in {"Hours_Studied": (4, 36), "Tutoring_Sessions": (None, 3.5)}.items():
    lo, hi = lim
    flag = pd.Series(False, index=df.index)
    if lo is not None:
        flag |= df[c] < lo
    flag |= df[c] > hi
    df[f"{c}_outlier"] = flag.astype(int)
    step(f"C6 Outlier {c}", f"Penanda {c}_outlier (aturan IQR 1,5x); nilai dipertahankan", flag.sum(),
         "Nilai plausibel secara substantif (bukan galat input)")

# C7. Turunan: kategori kinerja (label klasifikasi untuk tahap pemodelan)
q = df[TARGET].quantile([1 / 3, 2 / 3]).tolist()
df["Performance_Level"] = pd.cut(df[TARGET], [-1, q[0], q[1], 101],
                                 labels=["Rendah", "Sedang", "Tinggi"]).astype("string")
step("C7 Label klasifikasi", f"Performance_Level dari tertil Exam_Score (batas {q[0]:.0f} dan {q[1]:.0f})",
     len(df), "Mendukung pendekatan klasifikasi pada judul penelitian")

# Simpan data bersih (label asli)
df.to_csv(CLEAN, index=False)

# T1. Transformasi: pengodean untuk pemodelan
m = df.drop(columns=["Performance_Level"]).copy()
for c, order in ORDINAL.items():
    m[c] = m[c].map({v: i for i, v in enumerate(order)}).astype(int)
for c, one in BINARY.items():
    m[c + f"_{one}"] = (m[c] == one).astype(int)
    m = m.drop(columns=c)
for c, order in NOMINAL.items():
    for v in order[1:]:  # acuan: Negative
        m[f"{c}_{v}"] = (m[c] == v).astype(int)
    m = m.drop(columns=c)
m["Performance_Level"] = df["Performance_Level"].map({"Rendah": 0, "Sedang": 1, "Tinggi": 2})
m.to_csv(MODEL, index=False)
step("T1 Pengodean", "Ordinal -> 0/1/2; biner -> 0/1; Peer_Influence one-hot (acuan Negative)",
     len(m), "Siap untuk regresi/Random Forest; skala numerik belum distandarkan (dilakukan di dalam pipeline model)")

# I1. Integrasi: hanya satu sumber, tidak ada penggabungan tabel
step("I1 Integrasi", "Tidak diperlukan: hanya satu sumber (satu CSV). Hanya ditambahkan metadata kamus data", 0,
     "Tidak ada kunci untuk join; dicatat agar transparan")

pd.DataFrame(log).to_csv(TAB / "cleaning_log.csv", index=False)
print(pd.DataFrame(log).to_string(index=False))
print("clean:", df.shape, "| model:", m.shape, "| sisa NA:", int(df.isna().sum().sum()))
