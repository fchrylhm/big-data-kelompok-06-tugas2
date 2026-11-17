"""Profiling kualitas data: null, duplikasi, outlier, distribusi, inkonsistensi, label, skema."""
import json

import numpy as np
import pandas as pd
from scipy import stats

from config import (CATEGORICAL, COLS_WITH_NA, EXPECTED_COLUMNS, EXPECTED_SCHEMA, NUMERIC, RAW,
                    TAB, TARGET, VALID_RANGE)

df = pd.read_csv(RAW)
n = len(df)
summary = {"n_rows": n, "n_cols": df.shape[1]}

# 1. Profil kolom
rows = []
for c in df.columns:
    s = df[c]
    r = {"kolom": c, "dtype": str(s.dtype), "n_null": int(s.isna().sum()),
         "pct_null": round(100 * s.isna().mean(), 2), "n_unik": int(s.nunique())}
    if pd.api.types.is_numeric_dtype(s):
        r.update(min=s.min(), max=s.max(), mean=round(s.mean(), 2), median=s.median(),
                 std=round(s.std(), 2), skew=round(s.skew(), 2), kurtosis=round(s.kurt(), 2))
    rows.append(r)
pd.DataFrame(rows).to_csv(TAB / "profil_kolom.csv", index=False)

# 2. Null: pola dan uji mekanisme (dibandingkan terhadap Exam_Score)
miss = []
for c in COLS_WITH_NA:
    flag = df[c].isna()
    t, p = stats.mannwhitneyu(df.loc[flag, TARGET], df.loc[~flag, TARGET])
    miss.append({"kolom": c, "n_null": int(flag.sum()), "pct": round(100 * flag.mean(), 2),
                 "mean_skor_null": round(df.loc[flag, TARGET].mean(), 2),
                 "mean_skor_terisi": round(df.loc[~flag, TARGET].mean(), 2),
                 "p_mann_whitney": round(p, 4)})
pd.DataFrame(miss).to_csv(TAB / "profil_missing.csv", index=False)
summary["baris_dengan_null"] = int(df.isna().any(axis=1).sum())
summary["pola_null_per_baris"] = {int(k): int(v) for k, v in df.isna().sum(axis=1).value_counts().items()}
# apakah null saling berkaitan?
na_corr = df[COLS_WITH_NA].isna().astype(int).corr().round(3)
na_corr.to_csv(TAB / "profil_korelasi_null.csv")

# 3. Duplikasi
feat = [c for c in df.columns if c != TARGET]
summary["duplikat_baris_penuh"] = int(df.duplicated().sum())
summary["duplikat_fitur_saja"] = int(df.duplicated(subset=feat).sum())

# 4. Outlier (IQR 1.5 dan z-score 3) + validitas rentang
out = []
for c in NUMERIC + [TARGET]:
    q1, q3 = df[c].quantile([.25, .75]); i = q3 - q1
    lo, hi = q1 - 1.5 * i, q3 + 1.5 * i
    z = np.abs(stats.zscore(df[c]))
    vlo, vhi = VALID_RANGE[c]
    out.append({"kolom": c, "batas_bawah_iqr": lo, "batas_atas_iqr": hi,
                "n_outlier_bawah": int((df[c] < lo).sum()), "n_outlier_atas": int((df[c] > hi).sum()),
                "n_|z|>3": int((z > 3).sum()), "min": df[c].min(), "max": df[c].max(),
                "n_di_luar_rentang_logis": int(((df[c] < vlo) | (df[c] > vhi)).sum())})
pd.DataFrame(out).to_csv(TAB / "profil_outlier.csv", index=False)

# 5. Distribusi: normalitas + uji keseragaman
dist = []
for c in NUMERIC + [TARGET]:
    s = df[c]
    k2, p_norm = stats.normaltest(s)
    lo, hi = s.min(), s.max()
    ks, p_unif = stats.kstest(s, "uniform", args=(lo, hi - lo))
    dist.append({"kolom": c, "skewness": round(s.skew(), 2), "kurtosis_ekses": round(s.kurt(), 2),
                 "p_normaltest": float(f"{p_norm:.3g}"), "D_KS_seragam": round(ks, 3)})
pd.DataFrame(dist).to_csv(TAB / "profil_distribusi.csv", index=False)

# 6. Inkonsistensi kategori: spasi, kapitalisasi, level tak terduga
incons = []
for c in CATEGORICAL:
    s = df[c].dropna()
    incons.append({"kolom": c, "level": " | ".join(sorted(s.unique())),
                   "n_spasi_tepi": int((s != s.str.strip()).sum()),
                   "n_varian_kapitalisasi": int(s.str.lower().nunique() != s.nunique())})
pd.DataFrame(incons).to_csv(TAB / "profil_kategori.csv", index=False)

# 7. Label (target)
lab = {"min": df[TARGET].min(), "max": df[TARGET].max(), "mean": round(df[TARGET].mean(), 2),
       "median": df[TARGET].median(), "std": round(df[TARGET].std(), 2),
       "n_di_atas_100": int((df[TARGET] > 100).sum()), "n_null": int(df[TARGET].isna().sum()),
       "n_nilai_non_integer": int((df[TARGET] % 1 != 0).sum())}
summary["label"] = {k: (v.item() if hasattr(v, "item") else v) for k, v in lab.items()}
summary["baris_skor_di_atas_100"] = df.index[df[TARGET] > 100].tolist()

# 8. Skema
sch = []
for c in df.columns:
    exp = EXPECTED_SCHEMA.get(c)
    got = "int" if pd.api.types.is_integer_dtype(df[c]) else ("str" if not pd.api.types.is_numeric_dtype(df[c]) else "float")
    sch.append({"kolom": c, "harapan": exp, "aktual": got, "sesuai": exp == got})
pd.DataFrame(sch).to_csv(TAB / "profil_skema.csv", index=False)
summary["skema_sesuai"] = bool(all(r["sesuai"] for r in sch) and df.shape[1] == EXPECTED_COLUMNS)
summary["kolom_tak_terduga"] = sorted(set(df.columns) - set(EXPECTED_SCHEMA))

(TAB / "profil_ringkasan.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
print(json.dumps(summary, indent=2, ensure_ascii=False, default=str))
for f in ["profil_missing", "profil_outlier", "profil_distribusi"]:
    print(pd.read_csv(TAB / f"{f}.csv").to_string(index=False))
print(na_corr)
