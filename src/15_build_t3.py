"""Menyusun dokumen Tugas 3: laporan PDF, catatan eksperimen, penilaian risiko, draf Metode & Hasil, revisi Tugas 1-2."""
import json, shutil
import pandas as pd
from docs_common import *
import docs_sections as S

OUTD = MS; OUTD.mkdir(parents=True, exist_ok=True)
CITE_NOTE = ""

REV = pd.DataFrame([
 ["T1 Proposal 1.4 (pertanyaan 3 dan 4)", "Pertanyaan 3 (akurasi regresi) dan 4 (pengelompokan) belum terjawab pada Tugas 1-2.", f"Dijawab pada Tugas 3: MAE {f(mt.loc[S.LR,'MAE'],2)} poin dan R² {f(mt.loc[S.LR,'R2'],2)} pada test (CV {f(cvs.loc[S.LR,'R2_mean'],2)}); K-Means tidak menemukan klaster bermakna."],
 ["T1 Proposal 5.3-5.4 (metode dan metrik)", "Hanya R², RMSE, MAE, dan satu pembagian latih-uji; K-Means 'opsional'.", "Ditambah model dummy, regresi robust Huber, klasifikasi (logistik, RF), validation terpisah, CI bootstrap, validasi silang berulang, 30 seed, uji fairness; K-Means dikerjakan."],
 ["T1 Proposal 3.3 (sensitivitas data)", "Risiko privasi 'rendah' tanpa pengukuran.", f"Dikuantifikasi: dengan 8 atribut demografis ada {int(priv.iloc[2].n_baris_unik_k1)} siswa unik (k = 1) dan {pc(priv.iloc[2].persen_baris_k_kurang_5)} baris dengan k < 5. 'Rendah' hanya berlaku untuk data publik apa adanya."],
 ["T1 Draf Tinjauan Pustaka", "Studi dirujuk tanpa judul/sitasi; satu studi (tekanan teman sebaya pada siswa SMA) tidak dapat ditelusuri.", "Daftar pustaka terverifikasi ditambahkan (Long & Chen 2025; Glassow & Jerrim 2022; Sirin 2005; Credé dkk. 2010; Cortez & Silva 2008). Studi teman sebaya tidak disitasi sampai sumbernya ditemukan."],
 ["T1 Proposal 2 dan Data Card (URL)", "Penulisan URL Kaggle pada PDF Tugas 1 tidak memuat tanda hubung (`studentperformancefactors`).", "Gunakan URL kanonik https://www.kaggle.com/datasets/lainguyn123/student-performance-factors (sudah dipakai sejak Tugas 2)."],
 ["T1 Proposal 6 (struktur repositori)", "Berkas LICENSE dan `docs/milestones/tugas-1/` dijanjikan, tetapi tidak ada pada repositori Tugas 2.", "LICENSE (MIT untuk kode; data tetap CC0) dan berkas Tugas 1 ditambahkan pada repositori ini."],
 ["T2 Bagian 3.4 dan 3.5 (outlier `Exam_Score`)", "104 titik di luar batas IQR disebut 'ekor distribusi yang memang panjang' dan 'masuk akal secara substantif'.", f"Dikoreksi: {S.n_an} baris ({pc(S.anr.persen,2)}) adalah skor anomali yang tidak dapat dijelaskan fitur mana pun (residual +{f(S.anr.residual_min,0)} sampai +{f(S.anr.residual_maks,0)}; AUC prediksi {f(S.auc['AUC_Random Forest'],2)}). Tetap dipertahankan di data terolah, dilaporkan terpisah, dan ditangani lewat MAE/Huber."],
 ["T2 Bagian 5.4 (acuan R² ≈ 0,74)", "R² validasi silang 0,74 dipakai sebagai acuan awal.", f"Direvisi: R² bergantung pada jumlah anomali (test {f(mt.loc[S.LR,'R2'],2)}; validation {f(mv.loc[S.LR,'R2'],2)}; 30 seed {f(ss.loc['R2_Linear','min'],2)}-{f(ss.loc['R2_Linear','max'],2)}). MAE dan median galat dilaporkan sebagai metrik utama."],
 ["T2 Bagian 8 (analisis sensitivitas `_was_missing`)", "Disarankan, belum dikerjakan.", f"Dikerjakan: imputasi modus, penanda missing, dan pembuangan baris diimputasi mengubah MAE < 0,005 poin."],
 ["T2 Bagian 3.7 (`Performance_Level`)", "Batas tertil dihitung dari seluruh data.", "Dicatat sebagai keterbatasan kecil (dua bilangan bulat tetap: 66 dan 69); label tidak dipakai sebagai fitur."],
 ["T2 laporan PDF (URL release)", "URL release tercetak sebagai `https://github.com///releases/tag/tugas-2`.", f"Diperbaiki menjadi {REPO}/releases/tag/tugas-2 (pada versi Ayyubi; versi Muhamad Fahri Ilham perlu dicetak ulang dengan skrip `06_build_report.py`)."],
], columns=["Bagian", "Temuan", "Revisi"])
(ROOT / "docs").mkdir(exist_ok=True)
(ROOT / "docs" / "revisi_tugas1_tugas2.md").write_text("# Revisi hasil Tugas 1 dan Tugas 2 (dikerjakan pada Tugas 3)\n\n" + md_table(REV, [2, 3, 4]), encoding="utf-8")

cover = f"""---
title: "LAPORAN ANALISIS LANJUTAN, EVALUASI, DAN PENILAIAN RISIKO"
subtitle: "Tugas 3: Analisis Lanjutan, Evaluasi, dan Penilaian Risiko"
---

*Analisis Faktor-Faktor yang Memengaruhi Performa Akademik Siswa Menggunakan Pendekatan Regresi dan Klasifikasi pada Dataset Student Performance Factors*

| | |
|:--------------|:--------------------------------------------------------------|
| Nama | {NAMA} |
| NIM | {NIM} |
| Kelompok | {KEL} |
| Daftar anggota | Muhamad Fahri Ilham (2410631250016); {NAMA} ({NIM}) |
| Mata kuliah | Pengantar Big Data, Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang |
| URL repositori | {REPO} |
| URL release/tag tugas-3 | {URL_T3} |

### Kontribusi pribadi

- Merancang protokol evaluasi: pembagian *train/validation/test* (70/15/15, *seed* 42, stratifikasi), pencegahan kebocoran data, serta pemilihan model hanya pada *validation*.
- Membangun dan menjalankan baseline (model rata-rata, regresi linear, regresi Huber, regresi logistik), Random Forest, *tuning*, CI *bootstrap*, validasi silang berulang, dan uji 30 *seed*.
- Mengerjakan *error analysis*, analisis sensitivitas, *permutation importance*, ablasi dimensi, dan K-Means.
- Menyusun penilaian risiko (privasi/k-anonymity, keamanan, bias dan *fairness*, penyalahgunaan, pihak terdampak, risiko residual) serta dokumen keterbatasan.
- Menyusun draf bagian Metode Analitik dan Hasil untuk artikel, merevisi hasil Tugas 1 dan 2, dan menjalankan ulang pipeline Tugas 2 sebagai masukan Tugas 3 bersama pemilik pipeline data, Muhamad Fahri Ilham.

## Ringkasan Eksekutif

Model linear berganda, baseline Tugas 1, mengungguli Random Forest pada seluruh metrik: MAE {f(mt.loc[S.LR,'MAE'],2)} poin vs {f(mt.loc[S.RF,'MAE'],2)}, RMSE {f(mt.loc[S.LR,'RMSE'],2)} vs {f(mt.loc[S.RF,'RMSE'],2)} pada data *test* ({S.nte} siswa); selisih RMSE berpasangan {f(pair.delta_RMSE_RF_minus_LR,2)} {rng(pair.ci_lo, pair.ci_hi,2)}. Hubungan antara fitur dan skor ternyata hampir sepenuhnya linear dan aditif. **Temuan terpenting:** {S.n_an} dari 6.607 baris ({pc(S.anr.persen,2)}) memiliki skor +{f(S.anr.residual_min,0)} sampai +{f(S.anr.residual_maks,0)} poin di atas prediksi, tidak dapat diprediksi dari fitur apa pun (AUC {f(S.auc['AUC_Random Forest'],2)}), dan menyumbang {pc(dec.loc[S.LR,'persen_SSE_dari_anomali'])} dari galat kuadrat *test*. Akibatnya R² goyah antarpembagian data ({f(mv.loc[S.LR,'R2'],2)} pada *validation*, {f(mt.loc[S.LR,'R2'],2)} pada *test*), sementara pada baris non-anomali model linear hampir sempurna (R² {f(dec.loc[S.LR,'R2_normal'],3)}). `Attendance` dan `Hours_Studied` mendominasi kontribusi prediktif; dimensi individual (R² *test* {f(dm.loc['Individual/akademik','ablasi_LR_R2'],2)}) jauh di atas keluarga ({f(dm.loc['Keluarga/sosial-ekonomi','ablasi_LR_R2'],2)}) dan sekolah ({f(dm.loc['Sekolah/lingkungan','ablasi_LR_R2'],3)}). K-Means tidak menemukan klaster alami. Pada sisi risiko, membuang atribut sensitif justru memperburuk keadilan, dan Random Forest bias memprediksi skor terlalu tinggi bagi siswa rentan. Seluruh hasil adalah **asosiasi pada data yang kemungkinan sintetis**, bukan hubungan sebab-akibat.
"""

body = cover + "\n## 1. Rancangan Analisis\n" + S.sec_metode()
body += f"\n**Tabel 0.** Ringkasan pembagian data (seed {P['seed']}).\n\n" + md_table(split.reset_index().rename(columns={"split": "Bagian", "n": "n", "rata_rata_skor": "Rata-rata skor", "sd_skor": "SD", "Rendah_%": "Rendah %", "Sedang_%": "Sedang %", "Tinggi_%": "Tinggi %"})[["Bagian", "n", "Rata-rata skor", "SD", "Rendah %", "Sedang %", "Tinggi %"]].astype(str), [1.6, 1, 1.4, 1, 1.2, 1.2, 1.2])
body += "\n## 2. Hasil\n" + S.sec_hasil_regresi() + S.sec_hasil_klasifikasi() + S.sec_hasil_error() + S.sec_hasil_faktor() + S.sec_hasil_sens()
body += "\n## 3. Perbandingan dengan Teori dan Penelitian Terdahulu\n" + S.sec_perbandingan()
body += "\n## 4. Penilaian Risiko\n" + S.sec_risiko()
body += "\n## 5. Keputusan Model dan Keterbatasan\n" + S.sec_keputusan()
body += "\n## 6. Revisi Hasil Tugas 1 dan Tugas 2\n\n" + md_table(REV, [2, 3, 4])
body += f"""
## 7. Reproduksi

```
pip install -r requirements.txt
cd src
python 07_split.py && python 08_models.py && python 09_error_analysis.py && python 10_importance.py
python 11_sensitivity.py && python 12_clustering.py && python 13_fairness.py && python 14_privacy.py
python 15_build_t3.py
```

Seluruh skrip memakai *seed* {P['seed']}; waktu jalan 08_models.py sekitar {f(P['waktu_jalan_detik'],0)} detik pada satu inti CPU. Catatan parameter, *seed*, lipatan, versi data, dan keputusan model ada di `docs/milestones/tugas-3/catatan_eksperimen.md` dan `params.json`. Setiap anggota mengumpulkan URL release/tag **tugas-3** yang sama: {URL_T3}.

## Daftar Pustaka
{S.REFS}"""
(OUTD / "laporan_t3.md").write_text(body, encoding="utf-8")
pandoc(OUTD / "laporan_t3.md", OUTD / f"Tugas3_{NIM}_{NAMA.replace(' ', '_')}_Kelompok{KEL}.pdf")

# ---- dokumen pendukung ----
(OUTD / "penilaian_risiko.md").write_text("# Penilaian risiko dan keterbatasan (Tugas 3)\n" + S.sec_risiko() + S.sec_keputusan(), encoding="utf-8")
(OUTD / "draf_metode_hasil.md").write_text("# Draf bagian Metode Analitik dan Hasil (artikel)\n" + S.sec_metode() + S.sec_hasil_regresi() + S.sec_hasil_klasifikasi() + S.sec_hasil_error() + S.sec_hasil_faktor() + S.sec_hasil_sens(), encoding="utf-8")
tun = tune.head(5).copy().round(4).astype(str)
notes = f"""# Catatan eksperimen Tugas 3

| Item | Nilai |
|---|---|
| Versi data | `data/raw/StudentPerformanceFactors.csv`, SHA-256 `{P['versi_data_sha256_raw']}`; data terolah `student_performance_model_ready.csv` hasil `03_clean.py` |
| Seed | {P['seed']} (pembagian data, model, bootstrap, K-Means); 30 seed tambahan (1000-1029) untuk uji kestabilan |
| Pembagian | train {P['split']['train']} / validation {P['split']['validation']} / test {P['split']['test']}; stratifikasi desil `Exam_Score`; berkas `data/processed/split_assignment.csv` |
| Fitur | {P['n_fitur']} kolom (lihat `src/t3_common.py`: `FEATURES`); dikecualikan: `student_id`, `score_capped`, `Performance_Level`, penanda outlier; `*_was_missing` hanya untuk sensitivitas |
| Target | `Exam_Score` (regresi); `Performance_Level` (klasifikasi; batas 66 dan 69) |
| Validasi silang | {P['cv']} |
| Bootstrap | {P['bootstrap']} |
| RF regresi | {json.dumps(P['rf_regresi'], ensure_ascii=False)} |
| RF klasifikasi | {json.dumps(P['rf_klasifikasi'], ensure_ascii=False)} |
| Lingkungan | {json.dumps(P['lingkungan'])} |
| Waktu jalan 08_models.py | {P['waktu_jalan_detik']} detik (1 inti CPU) |

## Lima kombinasi RF terbaik di validation (grid 32 kombinasi, 200 pohon)

{md_table(tun.rename(columns={'val_RMSE':'RMSE val','val_MAE':'MAE val','val_R2':'R² val'}), [1,1,1,1,1,1])}
## Keputusan model

1. **Model direkomendasikan:** regresi linear (Huber bila MAE diutamakan). RF kalah pada RMSE (selisih berpasangan {f(pair.delta_RMSE_RF_minus_LR,3)} {rng(pair.ci_lo,pair.ci_hi)}), MAE, bias antarkelompok, dan kesederhanaan.
2. **Grid RF diperluas** setelah putaran pertama (optimum di batas grid `max_features` = 0,33 dan `min_samples_leaf` = 1); putaran kedua memberi optimum di bagian dalam. Grid kecil dipilih agar dapat dijalankan ulang cepat; hasil bukan optimum global.
3. **Huber ditambahkan** setelah *error analysis* menemukan {S.n_an} baris anomali yang menggeser intersep model kuadrat terkecil.
4. **Definisi 'skor > 75' sebagai ekor** pada analisis awal diganti dengan definisi berbasis residual (> 5 poin) karena skor > 75 juga mencakup siswa dengan prediksi tinggi yang sah.
5. **Anomali tidak dibuang**; hanya dipakai sebagai diagnostik (memakai target, bukan metrik operasional).
6. **`Gender` dipertahankan** walau tidak berkontribusi, agar audit fairness tetap dapat dilakukan; atribut `Learning_Disabilities` dan `Family_Income` tidak boleh dibuang.
7. **Test dipakai sekali** untuk metrik utama; analisis lanjutan (importance, sensitivitas) memakai test yang sama hanya untuk pelaporan, bukan pemilihan model.
"""
(OUTD / "catatan_eksperimen.md").write_text(notes, encoding="utf-8")
print("selesai:", [p.name for p in OUTD.iterdir()])
