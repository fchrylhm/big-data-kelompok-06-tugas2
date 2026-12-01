"""Analisis sensitivitas keputusan cleaning/fitur dan kestabilan terhadap seed pembagian data.

Varian (semua dinilai pada TEST yang sama, kecuali dinyatakan lain):
  V0 dasar | V1 + penanda *_was_missing | V2 latih tanpa 229 baris yang diimputasi | V3 latih tanpa baris score_capped
  V4a tanpa Gender | V4b tanpa Gender, Learning_Disabilities, Family_Income
  V5 (diagnostik, memakai target) latih tanpa 'baris anomali' sesuai 09 -> batas atas manfaat membersihkan anomali
Kestabilan: 30 seed pembagian 70/15/15 (stratifikasi sama) untuk model linear dan Huber.
Keluaran: tables/t3_sensitivitas_varian.csv, t3_sensitivitas_seed.csv, figures/fig18
"""
import json
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import HuberRegressor, LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import MS, SEED, TAB, TARGET, TEST_SIZE, VAL_SIZE
from t3_common import FEATURES, FLAGS, SENSITIVE, load, mae, plt, r2, rmse, savefig

P = json.loads((MS / "params.json").read_text()); rp = P["rf_regresi"]
d = load(); oof = pd.read_csv(TAB / "t3_prediksi_oof.csv"); d["anomali"] = oof.anomali.values
dev, te = d[d.split != "test"], d[d.split == "test"]; yt = te[TARGET].values
an_te = (d.loc[te.index, "anomali"] == 1).values  # anomali (flag OOF dari 09) pada baris test
lr = lambda: make_pipeline(StandardScaler(), LinearRegression())
hb = lambda: make_pipeline(StandardScaler(), HuberRegressor(epsilon=1.35, max_iter=2000))
rf = lambda: RandomForestRegressor(n_estimators=300, max_depth=rp["max_depth"], min_samples_leaf=rp["min_samples_leaf"],
                                   max_features=rp["max_features"], random_state=SEED, n_jobs=-1)
sens_drop = [c for c in FEATURES if c in SENSITIVE]
miss = dev[FLAGS].sum(axis=1) > 0
variants = {"V0 dasar (20 fitur)": (dev, FEATURES), "V1 + penanda missing": (dev, FEATURES + FLAGS),
            "V2 latih tanpa baris diimputasi": (dev[~miss], FEATURES), "V3 latih tanpa baris score_capped": (dev[dev.score_capped == 0], FEATURES),
            "V4a tanpa Gender": (dev, [c for c in FEATURES if c != "Gender_Male"]),
            "V4b tanpa Gender+Learning_Disabilities+Family_Income": (dev, [c for c in FEATURES if c not in SENSITIVE]),
            "V5 (diagnostik) latih tanpa anomali": (dev[dev.anomali == 0], FEATURES)}
rows = []
for vn, (tr, cols) in variants.items():
    for mn, mk in [("Linear", lr), ("Huber", hb), ("RF", rf)]:
        p = mk().fit(tr[cols], tr[TARGET]).predict(te[cols]); e = yt - p
        rows.append({"varian": vn, "model": mn, "n_latih": len(tr), "n_fitur": len(cols), "R2": r2(yt, p), "RMSE": rmse(yt, p), "MAE": mae(yt, p),
                     "MedAE": float(np.median(np.abs(e))), "MAE_normal": float(np.abs(e[~an_te]).mean())})
sv = pd.DataFrame(rows); sv.to_csv(TAB / "t3_sensitivitas_varian.csv", index=False)
print(sv.round(4).to_string(index=False)); print("anomali pada test:", int(an_te.sum()), "| baris diimputasi di dev:", int(miss.sum()))

# ---------- kestabilan terhadap seed pembagian ----------
strata = pd.qcut(d[TARGET], 10, duplicates="drop").astype(str); rows = []
for s in range(30):
    di, ti = train_test_split(d.index, test_size=TEST_SIZE, random_state=1000 + s, stratify=strata)
    a, b = d.loc[di], d.loc[ti]; r = {"seed": 1000 + s, "n_anomali_test": int(b.anomali.sum())}
    for mn, mk in [("Linear", lr), ("Huber", hb)]:
        p = mk().fit(a[FEATURES], a[TARGET]).predict(b[FEATURES])
        r.update({f"R2_{mn}": r2(b[TARGET], p), f"MAE_{mn}": mae(b[TARGET], p), f"RMSE_{mn}": rmse(b[TARGET], p)})
    rows.append(r)
ss = pd.DataFrame(rows); ss.to_csv(TAB / "t3_sensitivitas_seed.csv", index=False)
cor = np.corrcoef(ss.n_anomali_test, ss.R2_Linear)[0, 1]
summ = ss.drop(columns="seed").agg(["mean", "std", "min", "max"]).T; summ.to_csv(TAB / "t3_sensitivitas_seed_ringkasan.csv")
print(summ.round(4).to_string()); print("korelasi n_anomali_test vs R2 linear:", round(cor, 3))
pd.DataFrame([{"korelasi_n_anomali_vs_R2_linear": cor}]).to_csv(TAB / "t3_sensitivitas_seed_korelasi.csv", index=False)

fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
ax[0].scatter(ss.n_anomali_test, ss.R2_Linear, color="#2b6cb0", label="Linear"); ax[0].scatter(ss.n_anomali_test, ss.R2_Huber, color="#dd6b20", marker="x", label="Huber")
ax[0].set_xlabel("Jumlah baris anomali pada test"); ax[0].set_ylabel("R² test"); ax[0].set_title("R² ditentukan oleh jumlah anomali\n(30 seed pembagian)", fontsize=9); ax[0].legend(fontsize=7)
ax[1].scatter(ss.n_anomali_test, ss.MAE_Linear, color="#2b6cb0"); ax[1].scatter(ss.n_anomali_test, ss.MAE_Huber, color="#dd6b20", marker="x")
ax[1].set_xlabel("Jumlah baris anomali pada test"); ax[1].set_ylabel("MAE test"); ax[1].set_title("MAE jauh lebih stabil", fontsize=9)
savefig("fig18_sensitivitas_seed.png")
