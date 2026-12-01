"""Penilaian risiko privasi: keunikan kombinasi atribut (k-anonymity) pada data terolah.

Quasi-identifier (QI) yang mungkin diketahui pihak luar tentang seorang siswa: jenis kelamin, jenis sekolah,
pendapatan keluarga, pendidikan orang tua, jarak rumah, kesulitan belajar, akses internet, kegiatan ekstrakurikuler.
Dihitung ukuran kelompok ekuivalen (k) untuk 3 skenario QI. k kecil = siswa lebih mudah diidentifikasi ulang
bila data ini dihubungkan dengan sumber lain. (Dataset tidak memuat nama/alamat/ID asli.)
Keluaran: tables/t3_privasi_kanonim.csv
"""
import pandas as pd
from config import CLEAN, TAB

c = pd.read_csv(CLEAN)
sk = {"S1 demografis dasar (Gender, School_Type, Family_Income)": ["Gender", "School_Type", "Family_Income"],
      "S2 + pendidikan orang tua, jarak rumah": ["Gender", "School_Type", "Family_Income", "Parental_Education_Level", "Distance_from_Home"],
      "S3 + kesulitan belajar, akses internet, ekstrakurikuler": ["Gender", "School_Type", "Family_Income", "Parental_Education_Level",
                                                                   "Distance_from_Home", "Learning_Disabilities", "Internet_Access", "Extracurricular_Activities"]}
rows = []
for n, q in sk.items():
    g = c.groupby(q, dropna=False).size(); k = c.merge(g.rename("k").reset_index(), on=q)["k"]
    rows.append({"skenario": n, "n_atribut": len(q), "n_kombinasi": len(g), "k_minimum": int(k.min()), "k_median": float(k.median()),
                 "persen_baris_k_kurang_5": round(100 * (k < 5).mean(), 2), "persen_baris_k_kurang_10": round(100 * (k < 10).mean(), 2),
                 "n_baris_unik_k1": int((k == 1).sum())})
out = pd.DataFrame(rows); out.to_csv(TAB / "t3_privasi_kanonim.csv", index=False); print(out.to_string(index=False))
