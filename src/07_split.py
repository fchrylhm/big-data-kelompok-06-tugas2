"""Pembagian train / validation / test (70/15/15) dengan seed tetap.

Unit analisis = satu siswa; data cross-sectional tanpa ID berulang atau urutan waktu,
sehingga pembagian acak per baris tidak menimbulkan kebocoran antar-siswa maupun antar-waktu.
Stratifikasi memakai 10 desil Exam_Score agar sebaran target (termasuk ekor kanan) terjaga.
Keluaran: data/processed/split_assignment.csv, tables/t3_split_ringkasan.csv
"""
import pandas as pd
from scipy.stats import ks_2samp
from sklearn.model_selection import train_test_split

from config import SEED, SPLIT, TAB, TARGET, TEST_SIZE, VAL_SIZE
from t3_common import level_of, load

d = load(with_split=False)
strata = pd.qcut(d[TARGET], 10, duplicates="drop").astype(str)
dev_idx, test_idx = train_test_split(d.index, test_size=TEST_SIZE, random_state=SEED, stratify=strata)
tr_idx, val_idx = train_test_split(dev_idx, test_size=VAL_SIZE / (1 - TEST_SIZE), random_state=SEED,
                                   stratify=strata.loc[dev_idx])
d["split"] = "train"
d.loc[val_idx, "split"] = "validation"
d.loc[test_idx, "split"] = "test"
d[["student_id", "split"]].to_csv(SPLIT, index=False)

rows = []
for s in ["train", "validation", "test"]:
    x = d[d.split == s]
    lv = pd.Series(level_of(x[TARGET])).value_counts(normalize=True)
    rows.append({"split": s, "n": len(x), "persen": round(100 * len(x) / len(d), 1),
                 "rata_rata_skor": round(x[TARGET].mean(), 3), "sd_skor": round(x[TARGET].std(), 3),
                 "maks_skor": int(x[TARGET].max()), "n_skor_di_atas_75": int((x[TARGET] > 75).sum()),
                 "Rendah_%": round(100 * lv.get(0, 0), 1), "Sedang_%": round(100 * lv.get(1, 0), 1),
                 "Tinggi_%": round(100 * lv.get(2, 0), 1),
                 "p_KS_vs_train": 1.0 if s == "train" else round(ks_2samp(x[TARGET], d[d.split == "train"][TARGET]).pvalue, 3)})
out = pd.DataFrame(rows)
out.to_csv(TAB / "t3_split_ringkasan.csv", index=False)
print(out.to_string(index=False))
