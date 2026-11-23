"""Error analysis: penguraian galat, baris anomali, diagnostik residual, dan analisis per segmen.

Catatan metodologis:
  * "Baris anomali" = baris dengan residual out-of-fold model linear > 5 poin. Definisi ini memakai target,
    sehingga HANYA alat diagnostik untuk memahami sumber galat, bukan metrik kinerja operasional.
    Ambang 5 dipilih karena residual baris lain tidak pernah melebihi ~2 (ada celah lebar 2 -> 14,9).
  * Penguraian galat & diagnostik residual memakai prediksi TEST (model dilatih di train+validation).
  * Analisis per segmen memakai prediksi OUT-OF-FOLD (5-fold) atas seluruh 6.607 baris agar tiap segmen
    cukup besar; setiap baris diprediksi oleh model yang tidak melihat baris tersebut.
Keluaran: tables/t3_error_*.csv, t3_prediksi_oof.csv, figures/fig14-15
"""
import json
import numpy as np, pandas as pd
from scipy import stats
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import HuberRegressor, LinearRegression, LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import CLEAN, MS, SEED, TAB, TARGET
from t3_common import FEATURES, level_of, load, mae, plt, r2, rmse, savefig

THR = 5.0  # ambang residual anomali (poin)
P = json.loads((MS / "params.json").read_text())
d = load(); te = d[d.split == "test"].reset_index(drop=True)
pr = pd.read_csv(TAB / "t3_prediksi_test.csv"); assert (pr.student_id.values == te.student_id.values).all()
c = pd.read_csv(CLEAN); assert (c.student_id.values == d.student_id.values).all()
Xa = d[FEATURES]; ya = d[TARGET]

# ---------- 0. Prediksi out-of-fold (seluruh data) ----------
kf = KFold(5, shuffle=True, random_state=SEED); rp = P["rf_regresi"]
mk = {"pred_lr": make_pipeline(StandardScaler(), LinearRegression()),
      "pred_huber": make_pipeline(StandardScaler(), HuberRegressor(epsilon=1.35, max_iter=2000)),
      "pred_rf": RandomForestRegressor(n_estimators=300, max_depth=rp["max_depth"], min_samples_leaf=rp["min_samples_leaf"],
                                       max_features=rp["max_features"], random_state=SEED, n_jobs=-1)}
oof = d[["student_id", TARGET]].copy()
for k, m in mk.items():
    oof[k] = cross_val_predict(m, Xa, ya, cv=kf)
oof["res_lr"] = oof[TARGET] - oof.pred_lr
oof["anomali"] = (oof.res_lr.abs() > THR).astype(int)
oof.to_csv(TAB / "t3_prediksi_oof.csv", index=False)

# ---------- 1. Baris anomali ----------
an = oof[oof.anomali == 1]; rest = oof[oof.anomali == 0]
summ = {"n_anomali": len(an), "persen": 100 * len(an) / len(oof), "residual_min": an.res_lr.min(), "residual_maks": an.res_lr.max(),
        "residual_rata": an.res_lr.mean(), "semua_positif": bool((an.res_lr > 0).all()), "skor_min": an[TARGET].min(), "skor_maks": an[TARGET].max(),
        "skor_rata": an[TARGET].mean(), "maks_|residual|_baris_lain": rest.res_lr.abs().max(), "sd_residual_baris_lain": rest.res_lr.std(),
        "mae_baris_lain": rest.res_lr.abs().mean(), "rata_residual_baris_lain": rest.res_lr.mean()}
pd.DataFrame([summ]).to_csv(TAB / "t3_error_anomali_ringkasan.csv", index=False); print(pd.Series(summ).round(3).to_string())

num = ["Hours_Studied", "Attendance", "Previous_Scores", "Sleep_Hours", "Tutoring_Sessions", "Physical_Activity"]
cat = ["Gender", "School_Type", "Family_Income", "Learning_Disabilities", "Internet_Access", "Parental_Involvement", "Access_to_Resources",
       "Motivation_Level", "Peer_Influence", "Teacher_Quality", "Parental_Education_Level", "Distance_from_Home", "Extracurricular_Activities"]
a = oof.anomali.astype(bool); rows = []
for v in num:
    rows.append({"variabel": v, "uji": "Mann-Whitney", "p": stats.mannwhitneyu(d[a][v], d[~a][v]).pvalue,
                 "ringkas": f"rata-rata anomali {d[a][v].mean():.2f} vs lainnya {d[~a][v].mean():.2f}"})
for v in cat:
    ct = pd.crosstab(c[v], a); rate = (a.groupby(c[v]).mean() * 100).round(2)
    rows.append({"variabel": v, "uji": "Chi-kuadrat", "p": stats.chi2_contingency(ct)[1], "ringkas": "; ".join(f"{k} {x}%" for k, x in rate.items())})
asoc = pd.DataFrame(rows); asoc["lolos_Bonferroni"] = asoc.p < 0.05 / len(asoc); asoc.to_csv(TAB / "t3_error_anomali_asosiasi.csv", index=False)
auc = {}
skf = StratifiedKFold(5, shuffle=True, random_state=SEED)
for n, m in [("Regresi logistik", make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))),
             ("Random Forest", RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=SEED, n_jobs=-1))]:
    auc[n] = roc_auc_score(oof.anomali, cross_val_predict(m, Xa, oof.anomali, cv=skf, method="predict_proba")[:, 1])
pd.DataFrame([{"n_anomali": len(an), **{f"AUC_{k}": v for k, v in auc.items()}, "p_min": asoc.p.min(), "n_uji": len(asoc),
               "ambang_Bonferroni": 0.05 / len(asoc)}]).to_csv(TAB / "t3_error_prediktabilitas_anomali.csv", index=False)
print("AUC prediksi anomali dari fitur:", {k: round(v, 3) for k, v in auc.items()}); print(asoc.sort_values("p").head(4).round(4).to_string(index=False))

# ---------- 2. Penguraian galat (test) ----------
rows = []
for n, k in [("Regresi linear", "pred_lr"), ("Regresi robust (Huber)", "pred_huber"), ("Random Forest", "pred_rf")]:
    e = pr.y_true - pr[k]; an_t = (pr.y_true - pr.pred_lr) > THR; sse = (e ** 2).sum()
    rows.append({"model": n, "n_test": len(pr), "n_anomali_test": int(an_t.sum()), "persen_baris_anomali": 100 * an_t.mean(),
                 "persen_SSE_dari_anomali": 100 * (e[an_t] ** 2).sum() / sse,
                 "RMSE_semua": rmse(pr.y_true, pr[k]), "RMSE_normal": rmse(pr.y_true[~an_t], pr[k][~an_t]),
                 "MAE_semua": mae(pr.y_true, pr[k]), "MAE_normal": mae(pr.y_true[~an_t], pr[k][~an_t]),
                 "MedAE_semua": float(np.median(np.abs(e))), "R2_semua": r2(pr.y_true, pr[k]), "R2_normal": r2(pr.y_true[~an_t], pr[k][~an_t]),
                 "bias_normal": float(e[~an_t].mean()), "sd_residual_normal": float(e[~an_t].std())})
dec = pd.DataFrame(rows); dec.to_csv(TAB / "t3_error_penguraian.csv", index=False); print(dec.round(3).T.to_string(header=False))

# ---------- 3. Diagnostik residual ----------
def breusch_pagan(e, Xm):
    Z = np.column_stack([np.ones(len(Xm)), Xm]); y = e ** 2; b = np.linalg.lstsq(Z, y, rcond=None)[0]
    r2_ = 1 - ((y - Z @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum(); lm = len(y) * r2_
    return lm, stats.chi2.sf(lm, Z.shape[1] - 1), r2_
Xte = te[FEATURES].values; diag = []; an_t = ((pr.y_true - pr.pred_lr) > THR).values
for n, k in [("Regresi linear", "pred_lr"), ("Random Forest", "pred_rf")]:
    e = (pr.y_true - pr[k]).values; en = e[~an_t]; lm, p, rr = breusch_pagan(en, Xte[~an_t])
    diag.append({"model": n, "skew_semua": stats.skew(e), "kurtosis_ekses_semua": stats.kurtosis(e), "skew_normal": stats.skew(en),
                 "kurtosis_ekses_normal": stats.kurtosis(en), "BP_LM_normal": lm, "BP_p_normal": p, "BP_R2_normal": rr,
                 "sd_pembulatan_teoretis": 1 / np.sqrt(12)})
pd.DataFrame(diag).to_csv(TAB / "t3_error_diagnostik.csv", index=False); print(pd.DataFrame(diag).round(4).T.to_string(header=False))

fig, ax = plt.subplots(2, 2, figsize=(9, 6.6)); e = pr.y_true - pr.pred_lr
ax[0, 0].scatter(pr.pred_lr[~an_t], e[~an_t], s=7, alpha=.4, color="#2b6cb0", label="baris normal")
ax[0, 0].scatter(pr.pred_lr[an_t], e[an_t], s=22, color="#c53030", label="baris anomali"); ax[0, 0].axhline(0, color="k", lw=.8)
ax[0, 0].set_title("Residual vs prediksi (regresi linear, test)"); ax[0, 0].set_xlabel("Prediksi"); ax[0, 0].set_ylabel("Residual"); ax[0, 0].legend(fontsize=7)
ax[0, 1].hist(oof.res_lr, bins=80, color="#2b6cb0"); ax[0, 1].set_yscale("log"); ax[0, 1].set_title("Residual out-of-fold (regresi linear, 6.607 baris)")
ax[0, 1].set_xlabel("Residual"); ax[0, 1].set_ylabel("Jumlah (log)")
stats.probplot(e[~an_t], dist="norm", plot=ax[1, 0]); ax[1, 0].set_title("QQ-plot residual baris normal (linear)")
ax[1, 1].scatter(pr.pred_rf[~an_t], (pr.y_true - pr.pred_rf)[~an_t], s=7, alpha=.4, color="#2f855a")
ax[1, 1].scatter(pr.pred_rf[an_t], (pr.y_true - pr.pred_rf)[an_t], s=22, color="#c53030"); ax[1, 1].axhline(0, color="k", lw=.8)
ax[1, 1].set_title("Residual vs prediksi (Random Forest, test)"); ax[1, 1].set_xlabel("Prediksi"); ax[1, 1].set_ylabel("Residual")
savefig("fig14_residual_diagnostik.png")

# ---------- 4. Per segmen (OOF) ----------
seg = pd.DataFrame({"Gender": c.Gender, "Jenis_sekolah": c.School_Type, "Pendapatan_keluarga": c.Family_Income,
                    "Kesulitan_belajar": c.Learning_Disabilities, "Keterlibatan_orang_tua": c.Parental_Involvement,
                    "Akses_internet": c.Internet_Access, "Jarak_rumah": c.Distance_from_Home,
                    "Segmen_belajar_hadir": np.where(d.Hours_Studied >= d.Hours_Studied.median(), "belajar tinggi", "belajar rendah") + " / " +
                                            np.where(d.Attendance >= d.Attendance.median(), "hadir tinggi", "hadir rendah")})
rows = []
for col in seg.columns:
    for g, idx in seg.groupby(col).groups.items():
        y = oof.loc[idx, TARGET]; r = {"dimensi": col, "kelompok": g, "n": len(idx), "rata_skor": y.mean(),
                                       "persen_anomali": 100 * oof.loc[idx, "anomali"].mean()}
        for n, k in [("LR", "pred_lr"), ("RF", "pred_rf")]:
            e = y - oof.loc[idx, k]; en = e[oof.loc[idx, "anomali"] == 0]
            r.update({f"MAE_{n}": e.abs().mean(), f"MedAE_{n}": e.abs().median(), f"MAE_normal_{n}": en.abs().mean(), f"bias_{n}": e.mean()})
        rows.append(r)
segdf = pd.DataFrame(rows); segdf.to_csv(TAB / "t3_error_segmen.csv", index=False); print(segdf.round(3).to_string(index=False))

mis = []
for v in ["Attendance", "Hours_Studied"]:
    b = pd.qcut(d[v], 8, duplicates="drop"); g = oof[oof.anomali == 0].groupby(b[oof.anomali == 0], observed=True).res_lr.mean().reset_index()
    g.columns = ["bin", "residual_rata"]; g["variabel"] = v; g["bin"] = g["bin"].astype(str); mis.append(g)
mis = pd.concat(mis); mis.to_csv(TAB / "t3_error_residual_per_bin.csv", index=False)

fig, ax = plt.subplots(1, 2, figsize=(10, 4.3), gridspec_kw={"width_ratios": [1.5, 1]})
s2 = segdf.copy(); s2["label"] = s2.dimensi.str.replace("_", " ") + ": " + s2.kelompok; s2 = s2.iloc[::-1].reset_index(drop=True); yy = np.arange(len(s2))
ax[0].barh(yy - .2, s2.MAE_LR, .4, label="Regresi linear", color="#2b6cb0"); ax[0].barh(yy + .2, s2.MAE_RF, .4, label="Random Forest", color="#2f855a")
ax[0].set_yticks(yy); ax[0].set_yticklabels(s2.label, fontsize=6.5); ax[0].set_xlabel("MAE (out-of-fold, seluruh data)"); ax[0].legend(fontsize=7); ax[0].set_title("Galat per segmen")
ax[1].axhline(0, color="k", lw=.8)
for v, col in [("Attendance", "#2b6cb0"), ("Hours_Studied", "#dd6b20")]:
    m = mis[mis.variabel == v]; ax[1].plot(range(1, len(m) + 1), m.residual_rata, "o-", color=col, label=v)
ax[1].set_ylim(-0.5, 0.5); ax[1].set_title("Residual rata-rata per oktil\n(baris normal, regresi linear)", fontsize=9); ax[1].set_xlabel("Oktil (rendah ke tinggi)"); ax[1].legend(fontsize=7)
savefig("fig15_error_segmen.png")

# ---------- 5. Galat terbesar (test) ----------
top = pr.assign(res_lr=pr.y_true - pr.pred_lr).reindex((pr.y_true - pr.pred_lr).abs().sort_values(ascending=False).index).head(12)
top[["student_id", "y_true", "pred_lr", "pred_rf", "res_lr"]].to_csv(TAB / "t3_error_top12.csv", index=False)
