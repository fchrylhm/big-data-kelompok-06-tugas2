"""EDA: statistik dan visualisasi yang terkait dengan pertanyaan analitik Tugas 1."""
import warnings

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_val_score

from config import (BINARY, CLEAN, DIMENSIONS, FIG, MODEL, NUMERIC, ORDINAL, TAB, TARGET)

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", font_scale=0.95)
df = pd.read_csv(CLEAN)
mdl = pd.read_csv(MODEL)
CAT_ALL = list(ORDINAL) + list(BINARY) + ["Peer_Influence"]
ORDER = {**ORDINAL, "Peer_Influence": ["Negative", "Neutral", "Positive"],
         **{c: ["No", "Yes"] for c in ["Extracurricular_Activities", "Internet_Access", "Learning_Disabilities"]},
         "School_Type": ["Public", "Private"], "Gender": ["Female", "Male"]}


def save(name):
    plt.tight_layout(); plt.savefig(FIG / name, dpi=170); plt.close()


# --- Tabel 1: statistik deskriptif numerik
desc = df[NUMERIC + [TARGET]].describe().T[["count", "mean", "std", "min", "25%", "50%", "75%", "max"]]
desc["skew"] = df[NUMERIC + [TARGET]].skew()
desc.round(2).to_csv(TAB / "eda_deskriptif_numerik.csv")

# --- Tabel 2: frekuensi kategorikal
fr = []
for c in CAT_ALL:
    vc = df[c].value_counts()
    for k in ORDER[c]:
        fr.append({"variabel": c, "kategori": k, "n": int(vc[k]), "persen": round(100 * vc[k] / len(df), 1)})
pd.DataFrame(fr).to_csv(TAB / "eda_frekuensi_kategorikal.csv", index=False)

# --- Tabel 3: korelasi numerik/ordinal terhadap target
num_for_corr = NUMERIC + list(ORDINAL)
rows = []
for c in NUMERIC:
    r, p = stats.pearsonr(df[c], df[TARGET]); rho, ps = stats.spearmanr(df[c], df[TARGET])
    rows.append({"variabel": c, "jenis": "numerik", "pearson_r": r, "spearman_rho": rho, "p_pearson": p})
for c in ORDINAL:
    x = mdl[c]; r, p = stats.pearsonr(x, df[TARGET]); rho, ps = stats.spearmanr(x, df[TARGET])
    rows.append({"variabel": c, "jenis": "ordinal", "pearson_r": r, "spearman_rho": rho, "p_pearson": p})
cor = pd.DataFrame(rows).sort_values("pearson_r", key=abs, ascending=False)
cor.round(4).to_csv(TAB / "eda_korelasi_target.csv", index=False)

# --- Tabel 4: perbandingan kategori (eta^2 + Kruskal-Wallis)
rows = []
for c in CAT_ALL:
    groups = [df.loc[df[c] == k, TARGET].values for k in ORDER[c]]
    H, p = stats.kruskal(*groups)
    grand = df[TARGET].mean()
    ssb = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
    sst = ((df[TARGET] - grand) ** 2).sum()
    row = {"variabel": c, "eta_kuadrat": ssb / sst, "p_kruskal": p}
    for k, g in zip(ORDER[c], groups):
        row[f"mean_{k}"] = g.mean()
    rows.append(row)
eta = pd.DataFrame(rows).sort_values("eta_kuadrat", ascending=False)
eta.round(4).to_csv(TAB / "eda_kategorikal_eta.csv", index=False)

# --- Tabel 5: perbandingan dimensi (Q2). R2 validasi silang 5-fold per blok
X = mdl.drop(columns=["student_id", TARGET, "Performance_Level", "score_capped"], errors="ignore")
X = X[[c for c in X.columns if not c.endswith(("_was_missing", "_outlier"))]]
def cols_for(vars_):
    out = []
    for v in vars_:
        if v in BINARY:
            out.append(f"{v}_{BINARY[v]}")
        elif v == "Peer_Influence":
            out += ["Peer_Influence_Neutral", "Peer_Influence_Positive"]
        else:
            out.append(v)
    return out
kf = KFold(5, shuffle=True, random_state=42)
y = mdl[TARGET]
rows = []
for name, vs in {**DIMENSIONS, "Semua variabel": sum(DIMENSIONS.values(), [])}.items():
    r2 = cross_val_score(LinearRegression(), X[cols_for(vs)], y, cv=kf, scoring="r2")
    rows.append({"dimensi": name, "n_variabel": len(vs), "r2_cv_mean": r2.mean(), "r2_cv_std": r2.std()})
dim = pd.DataFrame(rows)
dim.round(4).to_csv(TAB / "eda_dimensi_r2.csv", index=False)

# R2 bila hanya Hours_Studied + Attendance + Previous_Scores
core = cross_val_score(LinearRegression(), X[["Hours_Studied", "Attendance", "Previous_Scores"]], y, cv=kf, scoring="r2").mean()
print("R2 CV tiga numerik utama:", round(core, 4))

# --- Tabel 6: koefisien terstandar (gambaran kontribusi, bukan kausal)
Xs = (X - X.mean()) / X.std()
lr = LinearRegression().fit(Xs, y)
beta = pd.DataFrame({"fitur": X.columns, "koef_terstandar": lr.coef_}).sort_values("koef_terstandar", key=abs, ascending=False)
beta.round(4).to_csv(TAB / "eda_koefisien_terstandar.csv", index=False)

# --- Tabel 7: segmen jam belajar x kehadiran (Q4 - indikasi awal pola kelompok)
df["Belajar"] = np.where(df.Hours_Studied >= df.Hours_Studied.median(), "Belajar tinggi", "Belajar rendah")
df["Hadir"] = np.where(df.Attendance >= df.Attendance.median(), "Hadir tinggi", "Hadir rendah")
seg = df.groupby(["Belajar", "Hadir"])[TARGET].agg(["count", "mean", "std"]).round(2)
seg.to_csv(TAB / "eda_segmen_belajar_hadir.csv")
lvl = pd.crosstab(df["Performance_Level"], df["Motivation_Level"], normalize="columns").round(3)
print(seg)

# ================= FIGUR =================
# F1 distribusi target
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
sns.histplot(df[TARGET], bins=range(54, 103, 1), ax=ax[0], color="#3b6ea5")
ax[0].axvline(df[TARGET].mean(), color="crimson", ls="--", label=f"rata-rata {df[TARGET].mean():.1f}")
ax[0].set(title="Distribusi Exam_Score", xlabel="Exam_Score"); ax[0].legend()
sns.boxplot(x=df[TARGET], ax=ax[1], color="#9ecae1"); ax[1].set(title="Boxplot Exam_Score", xlabel="Exam_Score")
save("fig01_distribusi_target.png")

# F2 distribusi numerik
fig, axes = plt.subplots(2, 3, figsize=(10, 5.2))
for a, c in zip(axes.ravel(), NUMERIC):
    sns.histplot(df[c], ax=a, bins=min(30, df[c].nunique()), color="#5b8db8"); a.set_title(c)
save("fig02_distribusi_numerik.png")

# F3 heatmap korelasi
cm = pd.concat([df[NUMERIC + [TARGET]], mdl[list(ORDINAL)]], axis=1).corr(method="spearman")
plt.figure(figsize=(8.2, 6.6))
sns.heatmap(cm, annot=True, fmt=".2f", cmap="RdBu_r", center=0, vmin=-.7, vmax=.7, annot_kws={"size": 6.5}, cbar_kws={"shrink": .7})
plt.title("Korelasi Spearman (numerik + ordinal)"); save("fig03_heatmap_korelasi.png")

# F4 korelasi terhadap target (batang)
c2 = cor.sort_values("spearman_rho")
plt.figure(figsize=(7, 4.6))
plt.barh(c2.variabel, c2.spearman_rho, color=["#c0392b" if v < 0 else "#2e86c1" for v in c2.spearman_rho])
plt.axvline(0, color="k", lw=.6); plt.xlabel("Spearman rho terhadap Exam_Score"); plt.title("Kekuatan hubungan variabel numerik/ordinal")
save("fig04_korelasi_target.png")

# F5 scatter
fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.8))
for a, c, col in zip(ax, ["Hours_Studied", "Attendance"], ["#2e86c1", "#27ae60"]):
    sns.regplot(x=df[c], y=df[TARGET], ax=a, scatter_kws={"alpha": .18, "s": 7, "color": col}, line_kws={"color": "crimson"})
    a.set(title=f"{c} vs Exam_Score (r = {df[c].corr(df[TARGET]):.2f})")
save("fig05_scatter_belajar_hadir.png")

# F6 boxplot kategorikal utama
top = ["Parental_Involvement", "Access_to_Resources", "Motivation_Level", "Family_Income", "School_Type", "Teacher_Quality"]
fig, axes = plt.subplots(2, 3, figsize=(10.5, 6))
for a, c in zip(axes.ravel(), top):
    sns.boxplot(data=df, x=c, y=TARGET, order=ORDER[c], ax=a, palette="Blues", showfliers=False); a.set_xlabel(""); a.set_title(c)
save("fig06_boxplot_kategorikal.png")

# F7 eta2
e2 = eta.sort_values("eta_kuadrat")
plt.figure(figsize=(7, 4.6)); plt.barh(e2.variabel, e2.eta_kuadrat * 100, color="#7d3c98")
plt.xlabel("Eta kuadrat (% varians Exam_Score)"); plt.title("Variabel kategorikal: ukuran efek terhadap Exam_Score")
save("fig07_eta_kategorikal.png")

# F8 dimensi
plt.figure(figsize=(6.6, 3.4)); d2 = dim.sort_values("r2_cv_mean")
plt.barh(d2.dimensi, d2.r2_cv_mean, color="#1f618d"); plt.xlabel("R² validasi silang (regresi linear)")
plt.title("Daya jelaskan per dimensi faktor"); save("fig08_dimensi_r2.png")

# F9 segmen heatmap
pv = df.pivot_table(index="Belajar", columns="Hadir", values=TARGET, aggfunc="mean").loc[["Belajar rendah", "Belajar tinggi"], ["Hadir rendah", "Hadir tinggi"]]
plt.figure(figsize=(4.8, 3.3)); sns.heatmap(pv, annot=True, fmt=".1f", cmap="YlGnBu", cbar=False)
plt.title("Rata-rata Exam_Score per segmen"); plt.ylabel(""); plt.xlabel(""); save("fig09_segmen.png")

# F10 pola missing
fig, ax = plt.subplots(figsize=(6.5, 3))
raw = pd.read_csv("data/raw/StudentPerformanceFactors.csv")
sns.barplot(x=raw.isna().sum()[raw.isna().sum() > 0].index, y=raw.isna().sum()[raw.isna().sum() > 0].values, color="#cb4335", ax=ax)
ax.set(title="Jumlah nilai kosong per kolom (data mentah)", ylabel="n"); save("fig10_missing.png")

print(cor.round(3).to_string(index=False)); print(eta.round(4).to_string(index=False))
print(dim.round(4).to_string(index=False)); print(beta.head(10).round(3).to_string(index=False))
print(df["Performance_Level"].value_counts().to_dict())
