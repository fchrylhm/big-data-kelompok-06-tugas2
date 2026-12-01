"""Feature importance & kontribusi dimensi (asosiasi prediktif, BUKAN sebab-akibat).

  * Permutation importance di TEST (30 pengacakan) per fitur dan per dimensi (kolom satu dimensi diacak serempak).
  * Koefisien terstandar regresi linear (bootstrap 500x pada dev) dan importance bawaan Random Forest (impuritas).
  * Ablasi dimensi: model dilatih hanya dengan satu dimensi (dev) dan dinilai di test.
Keluaran: tables/t3_importance_*.csv, t3_ablasi_dimensi.csv, figures/fig16-17
"""
import json
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import MS, SEED, TAB, TARGET
from t3_common import DIM_COLS, FEATURES, load, mae, plt, r2, rmse, savefig

P = json.loads((MS / "params.json").read_text()); rp = P["rf_regresi"]
d = load(); dev, te = d[d.split != "test"], d[d.split == "test"]
dim_of = {c: k for k, v in DIM_COLS.items() for c in v}
COL = {"Individual/akademik": "#2b6cb0", "Keluarga/sosial-ekonomi": "#dd6b20", "Sekolah/lingkungan": "#2f855a"}
mk_lr = lambda: make_pipeline(StandardScaler(), LinearRegression())
mk_rf = lambda: RandomForestRegressor(n_estimators=500, max_depth=rp["max_depth"], min_samples_leaf=rp["min_samples_leaf"],
                                      max_features=rp["max_features"], random_state=SEED, n_jobs=-1)
lr = mk_lr().fit(dev[FEATURES], dev[TARGET]); rf = mk_rf().fit(dev[FEATURES], dev[TARGET])
yt = te[TARGET].values; rng = np.random.default_rng(SEED); NREP = 30


def perm(model, cols_sets):
    """Penurunan R2 test saat kolom (satu atau banyak) diacak. cols_sets: {nama: [kolom]}."""
    base = r2(yt, model.predict(te[FEATURES])); out = {}
    for name, cols in cols_sets.items():
        drops = []
        for _ in range(NREP):
            X = te[FEATURES].copy(); idx = rng.permutation(len(X)); X[cols] = X[cols].values[idx]
            drops.append(base - r2(yt, model.predict(X)))
        out[name] = (np.mean(drops), np.std(drops))
    return out


# ---------- per fitur ----------
fe = {c: [c] for c in FEATURES}
pl, pf = perm(lr, fe), perm(rf, fe)
imp = pd.DataFrame({"fitur": FEATURES, "dimensi": [dim_of[c] for c in FEATURES],
                    "perm_LR_dR2": [pl[c][0] for c in FEATURES], "perm_LR_sd": [pl[c][1] for c in FEATURES],
                    "perm_RF_dR2": [pf[c][0] for c in FEATURES], "perm_RF_sd": [pf[c][1] for c in FEATURES],
                    "impuritas_RF": rf.feature_importances_})
# koefisien terstandar + bootstrap
Z = StandardScaler().fit(dev[FEATURES]); Xd = Z.transform(dev[FEATURES]); yd = dev[TARGET].values
beta = LinearRegression().fit(Xd, yd).coef_; B = []
for _ in range(500):
    i = rng.integers(0, len(yd), len(yd)); B.append(LinearRegression().fit(Xd[i], yd[i]).coef_)
B = np.array(B); imp["beta_std"] = beta; imp["beta_lo"] = np.percentile(B, 2.5, 0); imp["beta_hi"] = np.percentile(B, 97.5, 0)
imp["beta_signifikan"] = (imp.beta_lo > 0) | (imp.beta_hi < 0)
imp = imp.sort_values("perm_LR_dR2", ascending=False).reset_index(drop=True); imp.to_csv(TAB / "t3_importance_fitur.csv", index=False)
corr = {"spearman_permLR_vs_permRF": spearmanr(imp.perm_LR_dR2, imp.perm_RF_dR2)[0],
        "spearman_permRF_vs_impuritasRF": spearmanr(imp.perm_RF_dR2, imp.impuritas_RF)[0],
        "spearman_|beta|_vs_permRF": spearmanr(imp.beta_std.abs(), imp.perm_RF_dR2)[0]}
pd.DataFrame([corr]).to_csv(TAB / "t3_importance_korelasi_peringkat.csv", index=False); print(imp.round(4).to_string(index=False)); print(corr)

# ---------- per dimensi ----------
pdl, pdf = perm(lr, DIM_COLS), perm(rf, DIM_COLS); rows = []
for k, cols in DIM_COLS.items():
    rr = {"dimensi": k, "n_kolom": len(cols), "perm_LR_dR2": pdl[k][0], "perm_RF_dR2": pdf[k][0]}
    for n, mk in [("LR", mk_lr), ("RF", mk_rf)]:
        m = mk().fit(dev[cols], dev[TARGET]); p = m.predict(te[cols])
        rr.update({f"ablasi_{n}_R2": r2(yt, p), f"ablasi_{n}_MAE": mae(yt, p), f"ablasi_{n}_RMSE": rmse(yt, p)})
    rows.append(rr)
dm = pd.DataFrame(rows)
allr = {"dimensi": "Semua fitur", "n_kolom": len(FEATURES), "perm_LR_dR2": np.nan, "perm_RF_dR2": np.nan}
for n, m in [("LR", lr), ("RF", rf)]:
    p = m.predict(te[FEATURES]); allr.update({f"ablasi_{n}_R2": r2(yt, p), f"ablasi_{n}_MAE": mae(yt, p), f"ablasi_{n}_RMSE": rmse(yt, p)})
dm = pd.concat([dm, pd.DataFrame([allr])]); dm.to_csv(TAB / "t3_ablasi_dimensi.csv", index=False); print(dm.round(4).to_string(index=False))

# subset 3 fitur teratas (kesejajaran dengan EDA: Hours, Attendance, Previous_Scores)
top3 = ["Hours_Studied", "Attendance", "Previous_Scores"]; m3 = mk_lr().fit(dev[top3], dev[TARGET]); p3 = m3.predict(te[top3])
pd.DataFrame([{"fitur": "+".join(top3), "LR_test_R2": r2(yt, p3), "LR_test_MAE": mae(yt, p3), "LR_test_RMSE": rmse(yt, p3)}]).to_csv(TAB / "t3_ablasi_top3.csv", index=False)

# ---------- figur ----------
top = imp.head(12).iloc[::-1]; fig, ax = plt.subplots(1, 3, figsize=(11.5, 4.2))
for a, k, t in [(ax[0], "perm_LR", "Permutation importance\nregresi linear (test)"), (ax[1], "perm_RF", "Permutation importance\nRandom Forest (test)")]:
    a.barh(top.fitur, top[k + "_dR2"], xerr=top[k + "_sd"], color=[COL[x] for x in top.dimensi]); a.set_title(t, fontsize=9); a.set_xlabel("Penurunan R² saat diacak")
ax[1].set_yticklabels([])
b = imp.reindex(imp.beta_std.abs().sort_values(ascending=False).index).head(12).iloc[::-1]
ax[2].barh(b.fitur, b.beta_std, xerr=[b.beta_std - b.beta_lo, b.beta_hi - b.beta_std], color=[COL[x] for x in b.dimensi]); ax[2].axvline(0, color="k", lw=.8)
ax[2].set_title("Koefisien terstandar linear\n(CI 95% bootstrap)", fontsize=9); ax[2].set_xlabel("Poin skor per +1 SD")
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=v, label=k) for k, v in COL.items()], loc="lower center", ncol=3, fontsize=7.5, frameon=False)
plt.tight_layout(rect=(0, .05, 1, 1)); plt.savefig(__import__("config").FIG / "fig16_importance_fitur.png", dpi=150); plt.close()

dd = dm.iloc[::-1]; fig, ax = plt.subplots(1, 2, figsize=(9.5, 3.6)); y = np.arange(len(dd))
ax[0].barh(y - .2, dd.ablasi_LR_R2, .4, label="Linear", color="#2b6cb0"); ax[0].barh(y + .2, dd.ablasi_RF_R2, .4, label="Random Forest", color="#2f855a")
ax[0].set_yticks(y); ax[0].set_yticklabels(dd.dimensi); ax[0].set_xlabel("R² test (model hanya dengan dimensi tsb.)"); ax[0].legend(fontsize=7); ax[0].set_title("Ablasi: dimensi sebagai satu-satunya fitur", fontsize=9)
d2 = dm.iloc[:3].iloc[::-1]; y2 = np.arange(3)
ax[1].barh(y2 - .2, d2.perm_LR_dR2, .4, color="#2b6cb0"); ax[1].barh(y2 + .2, d2.perm_RF_dR2, .4, color="#2f855a")
ax[1].set_yticks(y2); ax[1].set_yticklabels(d2.dimensi); ax[1].set_xlabel("Penurunan R² saat dimensi diacak"); ax[1].set_title("Permutation importance per dimensi", fontsize=9)
savefig("fig17_dimensi.png")
