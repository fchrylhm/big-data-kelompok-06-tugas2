"""Fungsi bersama Tugas 3: fitur, dimensi, pembagian data, metrik, dan bootstrap."""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from config import FIG, MODEL, SEED, SPLIT, TAB, TARGET, LEVEL_CUTS

sns.set_theme(style="whitegrid", font_scale=0.9)
LEVELS = ["Rendah", "Sedang", "Tinggi"]

# 20 kolom fitur terkodekan (19 prediktor; Peer_Influence menjadi 2 kolom one-hot)
DIM_COLS = {
    "Individual/akademik": ["Hours_Studied", "Attendance", "Previous_Scores", "Motivation_Level",
                            "Sleep_Hours", "Physical_Activity", "Tutoring_Sessions",
                            "Extracurricular_Activities_Yes", "Learning_Disabilities_Yes", "Gender_Male"],
    "Keluarga/sosial-ekonomi": ["Parental_Involvement", "Family_Income", "Parental_Education_Level",
                                "Access_to_Resources", "Internet_Access_Yes"],
    "Sekolah/lingkungan": ["Teacher_Quality", "School_Type_Private", "Distance_from_Home",
                           "Peer_Influence_Neutral", "Peer_Influence_Positive"],
}
FEATURES = [c for cols in DIM_COLS.values() for c in cols]
FLAGS = ["Teacher_Quality_was_missing", "Parental_Education_Level_was_missing", "Distance_from_Home_was_missing"]
# Atribut sensitif / berisiko stigma yang diuji pada analisis fairness
SENSITIVE = ["Gender_Male", "Learning_Disabilities_Yes", "Family_Income"]
# Kolom yang SENGAJA tidak menjadi fitur: student_id (kunci), score_capped (turunan target),
# Performance_Level (turunan target -> kebocoran), penanda outlier (turunan fitur, redundan).


def level_of(y):
    y = np.asarray(y)
    return np.where(y <= LEVEL_CUTS[0], 0, np.where(y <= LEVEL_CUTS[1], 1, 2))


def load(with_split=True):
    d = pd.read_csv(MODEL)
    if with_split:
        d = d.merge(pd.read_csv(SPLIT), on="student_id", how="left")
        assert d["split"].notna().all(), "split_assignment.csv belum dibuat: jalankan 07_split.py"
    assert not set(FEATURES) - set(d.columns)
    return d


def rmse(y, p): return float(np.sqrt(np.mean((np.asarray(y) - np.asarray(p)) ** 2)))
def mae(y, p): return float(np.mean(np.abs(np.asarray(y) - np.asarray(p))))
def r2(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    return float(1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum())


def reg_metrics(y, p):
    return {"RMSE": rmse(y, p), "MAE": mae(y, p), "R2": r2(y, p)}


def boot_idx(n, B=2000, seed=SEED):
    return np.random.default_rng(seed).integers(0, n, size=(B, n))


def boot_reg(y, p, idx):
    """Bootstrap RMSE/MAE/R2 (vektor, B nilai per metrik)."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    yb, pb = y[idx], p[idx]
    e = yb - pb
    return {"RMSE": np.sqrt((e ** 2).mean(1)), "MAE": np.abs(e).mean(1),
            "R2": 1 - (e ** 2).sum(1) / ((yb - yb.mean(1, keepdims=True)) ** 2).sum(1)}


def ci(v, a=95):
    lo, hi = np.percentile(v, [(100 - a) / 2, 100 - (100 - a) / 2])
    return float(lo), float(hi)


def fmt(x, d=3): return f"{x:.{d}f}".replace(".", ",")


def savefig(name):
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=150)
    plt.close()
