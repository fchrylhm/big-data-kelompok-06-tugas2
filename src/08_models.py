"""Baseline, tuning, dan evaluasi model (regresi Exam_Score dan klasifikasi Performance_Level).

Protokol:
  1. Model dilatih di TRAIN, dibandingkan dan di-tuning di VALIDATION (satu-satunya dasar pemilihan).
  2. Hyperparameter terbaik dikunci, model dilatih ulang di TRAIN+VALIDATION (dev), lalu dievaluasi
     SATU KALI di TEST. Test tidak dipakai untuk keputusan apa pun.
  3. Kestabilan: 5-fold x 3 ulangan pada dev. Ketidakpastian test: bootstrap 2000x (persentil 95%).
Keluaran: tables/t3_*.csv, figures/fig11-13, docs/milestones/tugas-3/params.json
"""
import json, platform, time
import numpy as np, pandas as pd, sklearn
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import HuberRegressor, LinearRegression, LogisticRegression
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, confusion_matrix, f1_score)
from sklearn.model_selection import ParameterGrid, RepeatedKFold, cross_validate
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import EXPECTED_SHA256, MS, SEED, TAB, TARGET
from t3_common import (FEATURES, LEVELS, boot_idx, boot_reg, ci, fmt, level_of, load, plt, reg_metrics,
                       savefig)

t0 = time.time()
d = load()
tr, va, te = (d[d.split == s] for s in ["train", "validation", "test"])
dev = d[d.split != "test"]
X = lambda x: x[FEATURES]


# ---------------------------- REGRESI ----------------------------
def make_rf(**kw): return RandomForestRegressor(random_state=SEED, n_jobs=-1, **kw)

models = {"Rata-rata (dummy)": lambda: DummyRegressor(strategy="mean"),
          "Regresi linear (baseline)": lambda: make_pipeline(StandardScaler(), LinearRegression()),
          # Regresi robust: pembanding tambahan karena ~0,8% skor memiliki lonjakan tak terjelaskan (lihat 09)
          "Regresi robust (Huber)": lambda: make_pipeline(StandardScaler(), HuberRegressor(epsilon=1.35, max_iter=2000))}

# Tuning RF di validation (n_estimators=200 agar cepat; final memakai 500)
grid = ParameterGrid({"max_depth": [10, None], "min_samples_leaf": [1, 2, 5, 10],
                      "max_features": [0.15, 0.25, 0.33, 0.6]})
tune = []
for g in grid:
    m = make_rf(n_estimators=200, **g).fit(X(tr), tr[TARGET])
    tune.append({**g, **{f"val_{k}": v for k, v in reg_metrics(va[TARGET], m.predict(X(va))).items()}})
tune = pd.DataFrame(tune).sort_values("val_RMSE").reset_index(drop=True)
tune["max_depth"] = tune["max_depth"].astype(object).where(tune["max_depth"].notna(), "None")
tune.to_csv(TAB / "t3_tuning_rf.csv", index=False)
best = {k: (None if v == "None" else (int(v) if k != "max_features" else float(v))) for k, v in tune.iloc[0][["max_depth", "min_samples_leaf", "max_features"]].items()}
print("RF terbaik (validation):", best)
models["Random Forest"] = lambda: make_rf(n_estimators=500, **best)

# Evaluasi validation (fit di train) dan test (fit di dev)
val_rows, test_rows, preds = [], [], {"student_id": te.student_id.values, "y_true": te[TARGET].values}
fitted = {}
for name, mk in models.items():
    m = mk().fit(X(tr), tr[TARGET])
    val_rows.append({"model": name, **reg_metrics(va[TARGET], m.predict(X(va)))})
    m = mk().fit(X(dev), dev[TARGET]); fitted[name] = m
    p = m.predict(X(te)); preds[name] = p
    test_rows.append({"model": name, **reg_metrics(te[TARGET], p)})
pd.DataFrame(val_rows).to_csv(TAB / "t3_metrik_regresi_validation.csv", index=False)

# Bootstrap CI pada test + selisih berpasangan RF - linear
idx = boot_idx(len(te))
bs = {n: boot_reg(te[TARGET], preds[n], idx) for n in models}
for r in test_rows:
    for k in ["RMSE", "MAE", "R2"]:
        lo, hi = ci(bs[r["model"]][k]); r[f"{k}_lo"], r[f"{k}_hi"] = lo, hi
tdf = pd.DataFrame(test_rows); tdf.to_csv(TAB / "t3_metrik_regresi_test.csv", index=False)
dr = bs["Random Forest"]["RMSE"] - bs["Regresi linear (baseline)"]["RMSE"]
paired = {"delta_RMSE_RF_minus_LR": float(np.mean(dr)), "ci_lo": ci(dr)[0], "ci_hi": ci(dr)[1],
          "p_RF_lebih_baik": float((dr < 0).mean())}
pd.DataFrame([paired]).to_csv(TAB / "t3_selisih_berpasangan.csv", index=False)
print(tdf.round(3).to_string(index=False)); print(paired)

# Prediksi test disimpan (dipakai skrip analisis error)
pd.DataFrame({**preds, "split": "test"}).rename(columns={"Rata-rata (dummy)": "pred_dummy",
    "Regresi linear (baseline)": "pred_lr", "Regresi robust (Huber)": "pred_huber", "Random Forest": "pred_rf"}).to_csv(TAB / "t3_prediksi_test.csv", index=False)

# Kestabilan: 5-fold x 3 ulangan pada dev
cv = RepeatedKFold(n_splits=5, n_repeats=3, random_state=SEED)
srows = []
for name in ["Regresi linear (baseline)", "Regresi robust (Huber)", "Random Forest"]:
    r = cross_validate(models[name](), X(dev), dev[TARGET], cv=cv, n_jobs=1,
                       scoring={"R2": "r2", "RMSE": "neg_root_mean_squared_error", "MAE": "neg_mean_absolute_error"})
    srows.append({"model": name, "R2_mean": r["test_R2"].mean(), "R2_sd": r["test_R2"].std(),
                  "R2_min": r["test_R2"].min(), "R2_max": r["test_R2"].max(),
                  "RMSE_mean": -r["test_RMSE"].mean(), "RMSE_sd": r["test_RMSE"].std(),
                  "MAE_mean": -r["test_MAE"].mean(), "MAE_sd": r["test_MAE"].std(), "n_lipatan": len(r["test_R2"])})
pd.DataFrame(srows).to_csv(TAB / "t3_cv_stabilitas.csv", index=False)
print(pd.DataFrame(srows).round(3).to_string(index=False))

# ---------------------------- KLASIFIKASI ----------------------------
ytr, yva, yte, ydev = (level_of(x[TARGET]) for x in (tr, va, te, dev))
cg = ParameterGrid({"max_depth": [8, None], "min_samples_leaf": [1, 5, 10], "max_features": ["sqrt", 0.6]})
ctune = []
for g in cg:
    m = RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=-1, **g).fit(X(tr), ytr)
    ctune.append({**g, "val_macroF1": f1_score(yva, m.predict(X(va)), average="macro"),
                  "val_acc": accuracy_score(yva, m.predict(X(va)))})
ctune = pd.DataFrame(ctune).sort_values("val_macroF1", ascending=False).reset_index(drop=True)
ctune["max_depth"] = ctune["max_depth"].astype(object).where(ctune["max_depth"].notna(), "None")
ctune.to_csv(TAB / "t3_tuning_rf_klasifikasi.csv", index=False)
cb = ctune.iloc[0]
cbest = {"max_depth": None if cb.max_depth == "None" else int(cb.max_depth), "min_samples_leaf": int(cb.min_samples_leaf),
         "max_features": cb.max_features if cb.max_features == "sqrt" else float(cb.max_features)}
print("RF klasifikasi terbaik:", cbest)
cmodels = {"Mayoritas (dummy)": lambda: DummyClassifier(strategy="most_frequent"),
           "Regresi logistik (baseline)": lambda: make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000)),
           "Random Forest": lambda: RandomForestClassifier(n_estimators=500, random_state=SEED, n_jobs=-1, **cbest)}
SLUG = {"Mayoritas (dummy)": "dummy", "Regresi logistik (baseline)": "logistik", "Random Forest": "rf",
        "Regresi linear -> dibinkan": "linear_dibinkan", "Random Forest regresi -> dibinkan": "rfreg_dibinkan"}
crow, cpred = [], {}
cidx = boot_idx(len(te), seed=SEED + 1)
def cmet(y, p): return {"Akurasi": accuracy_score(y, p), "Macro-F1": f1_score(y, p, average="macro"),
                        "Balanced_acc": balanced_accuracy_score(y, p), "Salah_dua_tingkat": float((np.abs(y - p) == 2).mean())}
def boot_c(y, p):
    out = {"Akurasi": [], "Macro-F1": []}
    for i in cidx[:1000]:
        out["Akurasi"].append(accuracy_score(y[i], p[i])); out["Macro-F1"].append(f1_score(y[i], p[i], average="macro"))
    return out
cands = {n: mk().fit(X(dev), ydev).predict(X(te)) for n, mk in cmodels.items()}
cands["Regresi linear -> dibinkan"] = level_of(np.round(preds["Regresi linear (baseline)"]))
cands["Random Forest regresi -> dibinkan"] = level_of(np.round(preds["Random Forest"]))
for n, p in cands.items():
    p = np.asarray(p); b = boot_c(yte, p); rc = {f"Recall_{LEVELS[k]}": float((p[yte == k] == k).mean()) for k in range(3)}
    crow.append({"model": n, **cmet(yte, p), **rc, "Akurasi_lo": ci(b["Akurasi"])[0], "Akurasi_hi": ci(b["Akurasi"])[1],
                 "MacroF1_lo": ci(b["Macro-F1"])[0], "MacroF1_hi": ci(b["Macro-F1"])[1]})
    pd.DataFrame(confusion_matrix(yte, p, labels=[0, 1, 2]), index=[f"asli_{l}" for l in LEVELS],
                 columns=[f"pred_{l}" for l in LEVELS]).to_csv(TAB / f"t3_confusion_{SLUG[n]}.csv")
    cpred[n] = p
cdf = pd.DataFrame(crow); cdf.to_csv(TAB / "t3_metrik_klasifikasi.csv", index=False)
print(cdf.round(3).to_string(index=False))
pp = pd.read_csv(TAB / "t3_prediksi_test.csv")
pp["level_true"] = yte; pp["cls_lr"] = cands["Regresi logistik (baseline)"]; pp["cls_rf"] = cands["Random Forest"]
pp["cls_lr_reg_binned"] = cands["Regresi linear -> dibinkan"]; pp["cls_rf_reg_binned"] = cands["Random Forest regresi -> dibinkan"]
pp.to_csv(TAB / "t3_prediksi_test.csv", index=False)

# ---------------------------- FIGUR ----------------------------
fig, ax = plt.subplots(1, 3, figsize=(11, 3.9), sharex=True, sharey=True)
for a, (n, c) in zip(ax, [("Regresi linear (baseline)", "#2b6cb0"), ("Regresi robust (Huber)", "#dd6b20"), ("Random Forest", "#2f855a")]):
    a.scatter(te[TARGET], preds[n], s=7, alpha=.4, color=c)
    a.plot([55, 100], [55, 100], "r--", lw=1); a.set_title(f"{n}\nR² = {fmt(tdf.set_index('model').loc[n, 'R2'])}")
    a.set_xlabel("Exam_Score aktual")
ax[0].set_ylabel("Exam_Score prediksi"); savefig("fig11_prediksi_vs_aktual.png")

fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.4))
t = tdf.set_index("model")
for a, k in zip(ax, ["RMSE", "MAE", "R2"]):
    v = t[k]; err = [v - t[f"{k}_lo"], t[f"{k}_hi"] - v]
    a.bar(range(len(v)), v, yerr=err, capsize=3, color=["#a0aec0", "#2b6cb0", "#dd6b20", "#2f855a"])
    a.set_xticks(range(len(v))); a.set_xticklabels(["Dummy", "Linear", "Huber", "RF"]); a.set_title(f"{k} (test, CI 95%)")
savefig("fig12_metrik_regresi_ci.png")

fig, ax = plt.subplots(1, 2, figsize=(8, 3.6))
for a, n in zip(ax, ["Regresi logistik (baseline)", "Random Forest"]):
    cm = confusion_matrix(yte, cpred[n], labels=[0, 1, 2]); cmn = cm / cm.sum(1, keepdims=True)
    import seaborn as sns
    sns.heatmap(cmn, annot=cm, fmt="d", cmap="Blues", cbar=False, ax=a, xticklabels=LEVELS, yticklabels=LEVELS)
    a.set_title(n, fontsize=9); a.set_xlabel("Prediksi"); a.set_ylabel("Aktual")
savefig("fig13_confusion_klasifikasi.png")

# ---------------------------- CATATAN EKSPERIMEN ----------------------------
params = {"seed": SEED, "versi_data_sha256_raw": EXPECTED_SHA256, "split": {"train": len(tr), "validation": len(va), "test": len(te)},
          "fitur": FEATURES, "n_fitur": len(FEATURES), "target": TARGET,
          "rf_regresi": {**best, "n_estimators_tuning": 200, "n_estimators_final": 500, "dipilih_dari": "RMSE validation terendah"},
          "rf_klasifikasi": {**cbest, "dipilih_dari": "macro-F1 validation tertinggi"},
          "cv": "RepeatedKFold 5 lipatan x 3 ulangan pada dev (train+validation)", "bootstrap": "2000 resampel persentil 95% (regresi); 1000 (klasifikasi)",
          "lingkungan": {"python": platform.python_version(), "scikit-learn": sklearn.__version__, "numpy": np.__version__, "pandas": pd.__version__},
          "waktu_jalan_detik": round(time.time() - t0, 1)}
(MS / "params.json").write_text(json.dumps(params, indent=2, ensure_ascii=False))
print("selesai", params["waktu_jalan_detik"], "detik")
