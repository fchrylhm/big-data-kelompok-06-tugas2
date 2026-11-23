"""K-Means untuk pertanyaan analitik 4 (pengelompokan siswa). Analisis pelengkap, tanpa target.

  * Fitur: 6 numerik + 7 ordinal (13 kolom), distandarkan dengan statistik dev. Exam_Score TIDAK dipakai membentuk klaster.
  * Klaster dibentuk dari dev (train+validation); baris test hanya ditetapkan ke centroid terdekat.
  * k dipilih dari silhouette (k=2..8); pembanding nol: data yang tiap kolomnya diacak independen (struktur klaster dihapus,
    marginal tetap). Kestabilan: ARI antar 10 seed K-Means dan antar 20 subsampel 80%.
  * Kebermaknaan terhadap kinerja: eta-kuadrat Exam_Score menurut klaster pada TEST, dibandingkan dengan segmen 2x2 (EDA Tugas 2).
Keluaran: tables/t3_klaster_*.csv, figures/fig19
"""
import numpy as np, pandas as pd
from scipy.stats import kruskal
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, davies_bouldin_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from config import NUMERIC, ORDINAL, SEED, TAB, TARGET
from t3_common import load, plt, savefig, sns

CF = NUMERIC + list(ORDINAL)
d = load(); dev, te = d[d.split != "test"].copy(), d[d.split == "test"].copy()
sc = StandardScaler().fit(dev[CF]); Xd, Xt = sc.transform(dev[CF]), sc.transform(te[CF]); rng = np.random.default_rng(SEED)
Xnull = np.column_stack([rng.permutation(Xd[:, j]) for j in range(Xd.shape[1])])
km = lambda k, s=SEED: KMeans(n_clusters=k, n_init=10, random_state=s)
eta2 = lambda y, g: float(sum(len(y[g == k]) * (y[g == k].mean() - y.mean()) ** 2 for k in np.unique(g)) / ((y - y.mean()) ** 2).sum())

rows = []
for k in range(2, 9):
    m = km(k).fit(Xd); mn = km(k).fit(Xnull)
    rows.append({"k": k, "inertia": m.inertia_, "silhouette": silhouette_score(Xd, m.labels_), "davies_bouldin": davies_bouldin_score(Xd, m.labels_),
                 "silhouette_null": silhouette_score(Xnull, mn.labels_)})
sel = pd.DataFrame(rows); sel.to_csv(TAB / "t3_klaster_pemilihan_k.csv", index=False); print(sel.round(4).to_string(index=False))
K = int(sel.loc[sel.silhouette.idxmax(), "k"]); best = km(K).fit(Xd); print("k terpilih (silhouette):", K)

# kestabilan
labs = [km(K, s).fit(Xd).labels_ for s in range(10)]; ari_seed = [adjusted_rand_score(labs[0], l) for l in labs[1:]]
ari_sub = []
for _ in range(20):
    i = rng.choice(len(Xd), int(.8 * len(Xd)), replace=False); l = km(K).fit(Xd[i]).predict(Xd); ari_sub.append(adjusted_rand_score(best.labels_, l))

# kebermaknaan pada test + perbandingan dengan segmen 2x2
te["klaster"] = best.predict(Xt); y = te[TARGET].values
seg = np.where(dev.Hours_Studied >= dev.Hours_Studied.median(), 1, 0) * 2 + np.where(dev.Attendance >= dev.Attendance.median(), 1, 0)
seg_te = np.where(te.Hours_Studied >= dev.Hours_Studied.median(), 1, 0) * 2 + np.where(te.Attendance >= dev.Attendance.median(), 1, 0)
res = {"k": K, "silhouette": sel.loc[sel.k == K, "silhouette"].iloc[0], "silhouette_null": sel.loc[sel.k == K, "silhouette_null"].iloc[0],
       "ARI_antar_seed_rata": float(np.mean(ari_seed)), "ARI_antar_subsampel_rata": float(np.mean(ari_sub)),
       "eta2_klaster_test": eta2(y, te.klaster.values), "kruskal_p_klaster": kruskal(*[y[te.klaster == k] for k in range(K)]).pvalue,
       "eta2_segmen2x2_test": eta2(y, seg_te), "ARI_klaster_vs_segmen2x2": adjusted_rand_score(te.klaster, seg_te)}
pd.DataFrame([res]).to_csv(TAB / "t3_klaster_ringkasan.csv", index=False); print(pd.Series(res).round(4).to_string())

prof = pd.DataFrame(sc.transform(dev[CF]), columns=CF).groupby(best.labels_).mean(); prof.index = [f"K{i + 1}" for i in prof.index]
sz = pd.Series(best.labels_).value_counts().sort_index(); prof["n_dev"] = sz.values
prof["rata_Exam_Score_dev"] = dev.groupby(best.labels_)[TARGET].mean().values; prof["rata_Exam_Score_test"] = te.groupby("klaster")[TARGET].mean().values
prof["n_test"] = te.klaster.value_counts().sort_index().values; prof.to_csv(TAB / "t3_klaster_profil.csv"); print(prof.round(2).to_string())

fig, ax = plt.subplots(1, 3, figsize=(13, 4.8), gridspec_kw={"width_ratios": [1, 1.9, 1]})
ax[0].plot(sel.k, sel.silhouette, "o-", color="#2b6cb0", label="data asli"); ax[0].plot(sel.k, sel.silhouette_null, "s--", color="#a0aec0", label="kolom diacak (null)")
ax[0].set_xlabel("k"); ax[0].set_ylabel("Silhouette"); ax[0].set_title("Pemilihan k", fontsize=9); ax[0].legend(fontsize=7)
sns.heatmap(prof[CF], cmap="RdBu_r", center=0, annot=True, fmt=".1f", annot_kws={"size": 8}, cbar=False, ax=ax[1]); ax[1].set_title("Profil klaster (rata-rata terstandar)", fontsize=9)
ax[1].tick_params(axis="x", labelsize=8, rotation=60); ax[1].tick_params(axis="y", labelsize=8)
sns.boxplot(data=te, x="klaster", y=TARGET, ax=ax[2], color="#90cdf4", showfliers=False); ax[2].set_title(f"Exam_Score per klaster (test)\nη² = {res['eta2_klaster_test']:.3f}", fontsize=9)
ax[2].set_xticks(range(K)); ax[2].set_xticklabels([f"K{i + 1}" for i in range(K)])
savefig("fig19_klaster.png")
