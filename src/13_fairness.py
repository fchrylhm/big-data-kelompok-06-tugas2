"""Evaluasi bias dan fairness (prediksi out-of-fold, seluruh 6.607 baris).

Kasus penggunaan yang dibayangkan: sekolah memakai model untuk menandai siswa berkinerja Rendah agar mendapat dukungan.
Kesalahan yang paling merugikan = siswa Rendah yang TIDAK ditandai (false negative). Maka metrik utama:
  * TPR/FNR kelas Rendah per kelompok (equal opportunity), laju prediksi Rendah vs laju aktual (demographic parity),
  * bias regresi: rata-rata (aktual - prediksi) per kelompok; nilai negatif = skor kelompok DIPREDIKSI TERLALU TINGGI.
Kesenjangan (maks - min antar kelompok) diberi CI 95% bootstrap (300 resampel). Atribut: Gender, Family_Income,
Learning_Disabilities, Internet_Access, Distance_from_Home, School_Type, Parental_Education_Level.
Keluaran: tables/t3_fairness_*.csv, figures/fig20
"""
import json
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import CLEAN, MS, SEED, TAB, TARGET
from t3_common import FEATURES, SENSITIVE, level_of, load, plt, savefig

P = json.loads((MS / "params.json").read_text()); cb = {k: v for k, v in P["rf_klasifikasi"].items() if k != "dipilih_dari"}
d = load(); c = pd.read_csv(CLEAN); oof = pd.read_csv(TAB / "t3_prediksi_oof.csv")
assert (c.student_id.values == d.student_id.values).all() and (oof.student_id.values == d.student_id.values).all()
y = level_of(d[TARGET]); skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
G = {"Gender": c.Gender, "Family_Income": c.Family_Income, "Learning_Disabilities": c.Learning_Disabilities,
     "Internet_Access": c.Internet_Access, "Distance_from_Home": c.Distance_from_Home, "School_Type": c.School_Type,
     "Parental_Education_Level": c.Parental_Education_Level}

# ---------- prediksi kelas (out-of-fold) ----------
lg = lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
cols_a = FEATURES; cols_b = [x for x in FEATURES if x != "Gender_Male"]; cols_c = [x for x in FEATURES if x not in SENSITIVE]
preds = {"Logistik (semua fitur)": cross_val_predict(lg(), d[cols_a], y, cv=skf),
         "Logistik tanpa Gender": cross_val_predict(lg(), d[cols_b], y, cv=skf),
         "Logistik tanpa Gender, Learning_Disabilities, Family_Income": cross_val_predict(lg(), d[cols_c], y, cv=skf),
         "Random Forest klasifikasi": cross_val_predict(RandomForestClassifier(n_estimators=300, random_state=SEED, n_jobs=-1, **cb), d[FEATURES], y, cv=skf),
         "Regresi linear -> dibinkan": level_of(np.round(oof.pred_lr))}

def group_stats(p, yy, g):
    r = []
    for k in sorted(g.unique()):
        m = (g == k).values; yk, pk = yy[m], p[m]; pos = yk == 0
        r.append({"kelompok": k, "n": int(m.sum()), "laju_Rendah_aktual": float(pos.mean()), "laju_Rendah_prediksi": float((pk == 0).mean()),
                  "TPR_Rendah": float((pk[pos] == 0).mean()), "FPR_Rendah": float((pk[~pos] == 0).mean()), "akurasi": float((pk == yk).mean())})
    return r
rows = []
for mn, p in preds.items():
    for an, g in G.items():
        for r in group_stats(p, y, g): rows.append({"model": mn, "atribut": an, **r})
fc = pd.DataFrame(rows); fc.to_csv(TAB / "t3_fairness_klasifikasi.csv", index=False)

# ---------- kesenjangan + bootstrap ----------
rng = np.random.default_rng(SEED); B = 300; idx = rng.integers(0, len(y), (B, len(y))); gap = []
for mn, p in preds.items():
    for an, g in G.items():
        garr = g.values; ks = sorted(set(garr))
        def gaps(i):
            tpr, dp = [], []
            for k in ks:
                m = garr[i] == k; yk, pk = y[i][m], p[i][m]; tpr.append((pk[yk == 0] == 0).mean()); dp.append((pk == 0).mean())
            return max(tpr) - min(tpr), max(dp) - min(dp)
        pt = gaps(np.arange(len(y))); bs = np.array([gaps(i) for i in idx])
        gap.append({"model": mn, "atribut": an, "gap_TPR_Rendah": pt[0], "gap_TPR_lo": np.percentile(bs[:, 0], 2.5), "gap_TPR_hi": np.percentile(bs[:, 0], 97.5),
                    "gap_laju_prediksi": pt[1], "gap_laju_lo": np.percentile(bs[:, 1], 2.5), "gap_laju_hi": np.percentile(bs[:, 1], 97.5)})
gp = pd.DataFrame(gap); gp.to_csv(TAB / "t3_fairness_gap.csv", index=False)

# ---------- bias regresi per kelompok ----------
rows = []
for mn, k in [("Regresi linear", "pred_lr"), ("Regresi robust (Huber)", "pred_huber"), ("Random Forest", "pred_rf")]:
    e = (oof[TARGET] - oof[k]).values
    for an, g in G.items():
        garr = g.values; ks = sorted(set(garr)); bm = np.array([[e[i][garr[i] == q].mean() for q in ks] for i in idx[:200]])
        for j, q in enumerate(ks):
            rows.append({"model": mn, "atribut": an, "kelompok": q, "n": int((garr == q).sum()), "bias_rata": float(e[garr == q].mean()),
                         "bias_lo": float(np.percentile(bm[:, j], 2.5)), "bias_hi": float(np.percentile(bm[:, j], 97.5)),
                         "MAE": float(np.abs(e[garr == q]).mean())})
br = pd.DataFrame(rows); br.to_csv(TAB / "t3_fairness_bias_regresi.csv", index=False)

print(gp.round(3).to_string(index=False)); print(br[br.model != "Regresi robust (Huber)"].assign(sig=lambda x: (x.bias_lo > 0) | (x.bias_hi < 0)).query("sig").round(3).to_string(index=False))
print(fc[(fc.model == "Logistik (semua fitur)")].round(3).to_string(index=False))

# ---------- figur ----------
fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
b2 = br[br.model.isin(["Regresi linear", "Random Forest"]) & (br.atribut.isin(["Gender", "Family_Income", "Learning_Disabilities", "Internet_Access", "Distance_from_Home"]))].copy()
b2["label"] = b2.atribut.str.replace("_", " ") + ": " + b2.kelompok; labs = list(dict.fromkeys(b2.label)); yy = np.arange(len(labs))[::-1]
for off, (mn, col) in zip([-.15, .15], [("Regresi linear", "#2b6cb0"), ("Random Forest", "#2f855a")]):
    s = b2[b2.model == mn].set_index("label").loc[labs]
    ax[0].errorbar(s.bias_rata, yy + off, xerr=[s.bias_rata - s.bias_lo, s.bias_hi - s.bias_rata], fmt="o", ms=4, color=col, label=mn, capsize=2)
ax[0].axvline(0, color="k", lw=.8); ax[0].set_yticks(yy); ax[0].set_yticklabels(labs, fontsize=7); ax[0].legend(fontsize=7)
ax[0].set_xlabel("Bias rata-rata (aktual − prediksi), poin skor; CI 95%"); ax[0].set_title("Bias regresi per kelompok\n(negatif = skor diprediksi terlalu tinggi)", fontsize=9)
f2 = fc[fc.model.isin(["Logistik (semua fitur)", "Random Forest klasifikasi"]) & fc.atribut.isin(["Gender", "Family_Income", "Learning_Disabilities", "Internet_Access", "Distance_from_Home"])].copy()
f2["label"] = f2.atribut.str.replace("_", " ") + ": " + f2.kelompok; labs2 = list(dict.fromkeys(f2.label)); y2 = np.arange(len(labs2))[::-1]
for off, (mn, col) in zip([-.15, .15], [("Logistik (semua fitur)", "#2b6cb0"), ("Random Forest klasifikasi", "#2f855a")]):
    s = f2[f2.model == mn].set_index("label").loc[labs2]; ax[1].scatter(s.TPR_Rendah, y2 + off, color=col, label=mn, s=22)
ax[1].set_yticks(y2); ax[1].set_yticklabels(labs2, fontsize=7); ax[1].set_xlim(0.8, 1.0); ax[1].legend(fontsize=7, loc="lower left"); ax[1].set_xlabel("TPR kelas Rendah (recall)")
ax[1].set_title("Siswa Rendah yang berhasil ditandai\n(equal opportunity)", fontsize=9)
savefig("fig20_fairness.png")
