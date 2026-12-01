"""Isi bagian dokumen yang dipakai bersama (laporan Tugas 3 dan artikel Tugas 4). Semua angka dari tabel."""
import pandas as pd
from docs_common import *

ntr, nva, nte = int(split.loc["train", "n"]), int(split.loc["validation", "n"]), int(split.loc["test", "n"])
rf_p, rfc_p = P["rf_regresi"], P["rf_klasifikasi"]
def met(m, k): return f(mt.loc[m, k]); 
def metci(m, k, d=3): return f"{f(mt.loc[m, k], d)} {rng(mt.loc[m, k + '_lo'], mt.loc[m, k + '_hi'], d)}"
n_an = int(anr.n_anomali); sg = lambda dim, g, col: seg[(seg.dimensi == dim) & (seg.kelompok == g)].iloc[0][col]
V = lambda v, m, c: sv[(sv.varian.str.startswith(v)) & (sv.model == m)].iloc[0][c]
fg = lambda m, a, c: fgap[(fgap.model == m) & (fgap.atribut == a)].iloc[0][c]
fb = lambda m, a, g, c: fbias[(fbias.model == m) & (fbias.atribut == a) & (fbias.kelompok == g)].iloc[0][c]
LOGI, LOGI3, RFC = "Logistik (semua fitur)", "Logistik tanpa Gender, Learning_Disabilities, Family_Income", "Random Forest klasifikasi"


def sec_metode():
    return f"""
### Data dan rancangan analisis

Masukan analisis adalah berkas `student_performance_model_ready.csv` hasil Tugas 2 (6.607 baris; satu baris satu siswa; target `Exam_Score`, dengan satu skor 101 yang telah dibatasi menjadi 100). Fitur yang dipakai berjumlah {P['n_fitur']} kolom terkodekan yang mewakili 19 prediktor (variabel ordinal dikodekan 0/1/2, biner 0/1, `Peer_Influence` dua kolom *one-hot*). Kolom yang **sengaja tidak dipakai sebagai fitur** adalah `student_id` (kunci), `score_capped` dan `Performance_Level` (turunan target, akan menimbulkan kebocoran), serta penanda *outlier* (turunan fitur). Penanda `*_was_missing` hanya dipakai pada analisis sensitivitas.

Metode lanjutan yang dipilih untuk menjawab pertanyaan analitik 3 adalah **Random Forest Regressor** (Breiman, 2001), sesuai rencana Tugas 1, dengan **regresi linear berganda sebagai baseline**. Pembanding tambahan adalah model rata-rata (*dummy*) sebagai batas bawah dan **regresi robust Huber** (Huber, 1964), yang ditambahkan setelah *error analysis* menunjukkan adanya skor anomali (bagian Hasil). Karena judul penelitian mencakup klasifikasi, target `Performance_Level` (Rendah ≤ 66, Sedang 67–69, Tinggi ≥ 70; tertil dari Tugas 2) diprediksi dengan regresi logistik (baseline) dan Random Forest Classifier. K-Means dipakai sebagai analisis pelengkap untuk pertanyaan analitik 4.

### Pembagian data dan pencegahan kebocoran

Unit analisis adalah siswa. Dataset bersifat *cross-sectional* tanpa ID berulang dan tanpa urutan waktu, sehingga pembagian acak per baris tidak menimbulkan kebocoran antarsiswa maupun antarwaktu. Data dibagi menjadi *train* {ntr:,} baris (70%), *validation* {nva} baris (15%), dan *test* {nte} baris (15%) dengan stratifikasi pada desil `Exam_Score` dan *seed* {P['seed']}. Seluruh pemilihan model dan *hyperparameter* hanya memakai *validation*. Setelah dikunci, model dilatih ulang pada *train + validation* dan dievaluasi **satu kali** pada *test*. Standardisasi dilakukan di dalam *pipeline* sehingga statistik hanya dihitung dari data latih. Catatan: batas `Performance_Level` (66 dan 69) berasal dari tertil seluruh data pada Tugas 2; karena berupa dua bilangan bulat tetap, dampaknya terhadap kebocoran dinilai dapat diabaikan, tetapi dicatat sebagai keterbatasan.

### Pelatihan, tuning, dan evaluasi

*Hyperparameter* Random Forest dipilih dengan *grid search* pada *validation* (`max_depth` ∈ {{10, tanpa batas}}, `min_samples_leaf` ∈ {{1, 2, 5, 10}}, `max_features` ∈ {{0,15; 0,25; 0,33; 0,6}}, 200 pohon; 32 kombinasi) berdasarkan RMSE terendah. Kombinasi terpilih: `max_depth` = tanpa batas, `min_samples_leaf` = {rf_p['min_samples_leaf']}, `max_features` = {f(rf_p['max_features'], 2)}; model akhir memakai 500 pohon. Untuk klasifikasi, kombinasi dipilih berdasarkan *macro-F1* validation. Metrik regresi adalah RMSE, MAE, dan R². Ketidakpastian pada *test* dinyatakan dengan *bootstrap* 2.000 resampel (persentil 95%), dan kestabilan dinilai dengan validasi silang 5-lipatan × 3 ulangan pada data *development* (*train + validation*) serta 30 *seed* pembagian data yang berbeda. Metrik klasifikasi adalah akurasi, *macro-F1*, *balanced accuracy*, *recall* per kelas, dan proporsi kesalahan dua tingkat (Rendah ↔ Tinggi). Seluruh eksperimen memakai Python {P['lingkungan']['python']}, scikit-learn {P['lingkungan']['scikit-learn']} (Pedregosa dkk., 2011), dan *seed* tunggal {P['seed']}.

### Analisis galat, kontribusi faktor, sensitivitas, dan fairness

*Error analysis* memeriksa residual (uji Breusch–Pagan dan bentuk sebaran), penguraian galat, dan galat per segmen. Analisis per segmen memakai prediksi *out-of-fold* (5-lipatan) atas seluruh 6.607 baris agar tiap segmen cukup besar. Kontribusi faktor dinilai dengan *permutation importance* pada *test* (30 pengacakan; per fitur dan per dimensi), koefisien terstandar linear, dan ablasi dimensi. Karena impuritas Random Forest bias terhadap variabel dengan banyak nilai (Strobl dkk., 2007), importance bawaan hanya dipakai sebagai pembanding. Sensitivitas diuji terhadap keputusan *cleaning* dan atribut sensitif. Evaluasi *fairness* memakai *equal opportunity* (selisih TPR kelas Rendah antarkelompok; Hardt dkk., 2016), selisih laju prediksi, dan bias rata-rata regresi per kelompok dengan CI *bootstrap*. Pengelompokan memakai K-Means pada 13 fitur numerik dan ordinal terstandar, dengan k dipilih dari *silhouette* (Rousseeuw, 1987) dan dibandingkan dengan data yang kolomnya diacak independen sebagai pembanding nol.
"""


def sec_hasil_regresi():
    t = pd.DataFrame([[n, metci(m, "RMSE", 2), metci(m, "MAE", 2), metci(m, "R2", 2)] for n, m in
                      [("Rata-rata (dummy)", DU), ("Regresi linear (baseline)", LR), ("Regresi robust (Huber)", HB), ("Random Forest", RF)]],
                     columns=["Model", "RMSE [CI 95%]", "MAE [CI 95%]", "R² [CI 95%]"])
    c = pd.DataFrame([[n, f(mv.loc[m, "R2"], 3), f(mv.loc[m, "RMSE"], 2), f"{f(cvs.loc[m, 'R2_mean'])} ± {f(cvs.loc[m, 'R2_sd'])}", f(cvs.loc[m, "RMSE_mean"], 2), f(cvs.loc[m, "MAE_mean"], 3)]
                      for n, m in [("Regresi linear", LR), ("Regresi robust (Huber)", HB), ("Random Forest", RF)]],
                     columns=["Model", "R² validation", "RMSE validation", "R² CV (rata-rata ± SD)", "RMSE CV", "MAE CV"])
    return f"""
### Kinerja model regresi

Tabel 1 menyajikan kinerja pada data *test* ({nte} siswa). Seluruh model jauh melampaui model rata-rata (RMSE {f(mt.loc[DU,'RMSE'],2)}). Baseline regresi linear mencapai MAE {f(mt.loc[LR,'MAE'],2)} poin dan R² {f(mt.loc[LR,'R2'],2)}, sedangkan Random Forest tidak lebih baik: RMSE {f(mt.loc[RF,'RMSE'],2)}, MAE {f(mt.loc[RF,'MAE'],2)}, R² {f(mt.loc[RF,'R2'],2)}. Selisih RMSE berpasangan (Random Forest − linear) adalah +{f(pair.delta_RMSE_RF_minus_LR,3)} {rng(pair.ci_lo, pair.ci_hi)}; seluruh interval berada di atas nol, sehingga **baseline linear lebih baik secara konsisten**. Regresi Huber memberi MAE sedikit lebih rendah ({f(mt.loc[HB,'MAE'],3)}) tetapi RMSE dan R² praktis sama dengan model linear.

**Tabel 1.** Kinerja regresi pada data *test* (model dilatih pada *train + validation*).

{md_table(t, [3, 3, 3, 3])}
**Tabel 2.** Kinerja pada *validation* dan validasi silang berulang (5-lipatan × 3, n = {int(cvs.iloc[0].n_lipatan)} lipatan).

{md_table(c, [2.6, 1.5, 1.6, 2.6, 1.3, 1.3])}
Angka R² tidak stabil antarpembagian data: {f(mv.loc[LR,'R2'],2)} pada *validation*, {f(mt.loc[LR,'R2'],2)} pada *test*, dan {f(cvs.loc[LR,'R2_mean'],2)} rata-rata validasi silang untuk model linear yang sama, dengan CI *bootstrap* *test* yang lebar ({rng(mt.loc[LR,'R2_lo'], mt.loc[LR,'R2_hi'],2)}). Penyebabnya diuraikan pada bagian *error analysis*: R² ditentukan oleh jumlah baris anomali yang kebetulan jatuh pada suatu bagian data, bukan oleh kualitas model pada sebagian besar siswa. Pada 30 *seed* pembagian berbeda, R² *test* model linear berkisar {f(ss.loc['R2_Linear','min'],2)} hingga {f(ss.loc['R2_Linear','max'],2)} (rata-rata {f(ss.loc['R2_Linear','mean'],2)}, SD {f(ss.loc['R2_Linear','std'],2)}) dan berkorelasi {f(ssc,2)} dengan jumlah anomali pada *test*, sedangkan MAE jauh lebih stabil ({f(ss.loc['MAE_Linear','min'],2)} hingga {f(ss.loc['MAE_Linear','max'],2)}).
{fig('fig11_prediksi_vs_aktual.png', 'Prediksi versus aktual pada data test. Titik jauh di atas garis putus-putus adalah skor anomali.', 100)}{fig('fig12_metrik_regresi_ci.png', 'Metrik regresi pada data test dengan CI 95% bootstrap.', 92)}
"""


def sec_hasil_klasifikasi():
    rows = [[n, f"{f(cls.loc[m,'Akurasi'])} {rng(cls.loc[m,'Akurasi_lo'], cls.loc[m,'Akurasi_hi'])}", f"{f(cls.loc[m,'Macro-F1'])} {rng(cls.loc[m,'MacroF1_lo'], cls.loc[m,'MacroF1_hi'])}",
             f"{f(cls.loc[m,'Recall_Rendah'],2)} / {f(cls.loc[m,'Recall_Sedang'],2)} / {f(cls.loc[m,'Recall_Tinggi'],2)}", pc(100 * cls.loc[m, "Salah_dua_tingkat"])]
            for n, m in [("Mayoritas (dummy)", "Mayoritas (dummy)"), ("Regresi logistik (baseline)", "Regresi logistik (baseline)"), ("Random Forest Classifier", "Random Forest"),
                         ("Regresi linear → dibinkan", "Regresi linear -> dibinkan"), ("Random Forest regresi → dibinkan", "Random Forest regresi -> dibinkan")]]
    t = pd.DataFrame(rows, columns=["Model", "Akurasi [CI 95%]", "Macro-F1 [CI 95%]", "Recall Rendah / Sedang / Tinggi", "Salah dua tingkat"])
    return f"""
### Kinerja klasifikasi `Performance_Level`

Regresi logistik mencapai akurasi {f(cls.loc['Regresi logistik (baseline)','Akurasi'],3)} dan *macro-F1* {f(cls.loc['Regresi logistik (baseline)','Macro-F1'],3)} (Tabel 3), jauh di atas model mayoritas (*macro-F1* {f(cls.loc['Mayoritas (dummy)','Macro-F1'],2)}). Random Forest Classifier lebih rendah (akurasi {f(cls.loc['Random Forest','Akurasi'],3)}), konsisten dengan temuan regresi. Kesalahan dua tingkat (Rendah ↔ Tinggi) hampir tidak terjadi (≤ {pc(100*cls.loc['Random Forest','Salah_dua_tingkat'])}); kesalahan hampir seluruhnya terjadi di batas kelas bersebelahan. Tingginya akurasi bersifat wajar karena label diturunkan dari skor yang hampir deterministik terhadap fitur (lihat bagian berikut).

**Tabel 3.** Kinerja klasifikasi pada data *test*.

{md_table(t, [3, 2.6, 2.6, 2.6, 1.3])}{fig('fig13_confusion_klasifikasi.png', 'Matriks konfusi pada data test (angka = jumlah siswa; warna = proporsi per kelas aktual).', 78)}
"""


def sec_hasil_error():
    t = pd.DataFrame([[n, pc(dec.loc[m, "persen_SSE_dari_anomali"]), f(dec.loc[m, "RMSE_semua"], 2), f(dec.loc[m, "RMSE_normal"], 2), f(dec.loc[m, "MAE_semua"], 3), f(dec.loc[m, "MAE_normal"], 3),
                       f(dec.loc[m, "R2_semua"], 3), f(dec.loc[m, "R2_normal"], 3), f(dec.loc[m, "bias_normal"], 3)]
                      for n, m in [("Regresi linear", LR), ("Regresi robust (Huber)", HB), ("Random Forest", RF)]],
                     columns=["Model", "% galat kuadrat dari anomali", "RMSE semua", "RMSE normal", "MAE semua", "MAE normal", "R² semua", "R² normal", "Bias normal"])
    sg_rows = [("Kesulitan_belajar", "No", "Tanpa kesulitan belajar"), ("Kesulitan_belajar", "Yes", "Dengan kesulitan belajar"), ("Akses_internet", "Yes", "Akses internet: ada"), ("Akses_internet", "No", "Akses internet: tidak ada"),
               ("Jarak_rumah", "Near", "Jarak rumah: dekat"), ("Jarak_rumah", "Far", "Jarak rumah: jauh"), ("Pendapatan_keluarga", "Low", "Pendapatan: rendah"), ("Pendapatan_keluarga", "High", "Pendapatan: tinggi"),
               ("Gender", "Female", "Perempuan"), ("Gender", "Male", "Laki-laki")]
    s = pd.DataFrame([[lab, int(sg(d, g, "n")), pc(sg(d, g, "persen_anomali"), 2), f(sg(d, g, "MAE_LR"), 3), f(sg(d, g, "MAE_normal_LR"), 3), f(sg(d, g, "bias_RF"), 2), f(sg(d, g, "MAE_RF"), 2)] for d, g, lab in sg_rows],
                     columns=["Segmen", "n", "% anomali", "MAE linear", "MAE linear (normal)", "Bias RF", "MAE RF"])
    asc = aso.sort_values("p").iloc[0]
    return f"""
### Analisis galat: dua populasi dalam satu target

**Temuan utama.** Residual model linear *out-of-fold* pada 6.607 baris membentuk **dua kelompok yang terpisah tegas**. Sebanyak {n_an} baris ({pc(anr.persen,2)}) memiliki residual antara +{f(anr.residual_min,1)} dan +{f(anr.residual_maks,1)} poin; seluruhnya positif, dengan skor aktual {int(anr.skor_min)} hingga {int(anr['skor_maks'])} (rata-rata {f(anr.skor_rata,1)}). Seluruh {6607-n_an:,} baris lainnya memiliki galat absolut tidak lebih dari {f(anr['maks_|residual|_baris_lain'],2)} poin, dengan simpangan baku residual {f(anr.sd_residual_baris_lain,3)} — hanya sedikit di atas simpangan baku galat pembulatan skor bilangan bulat ({f(dg.iloc[0].sd_pembulatan_teoretis,3)}). Dengan kata lain, untuk lebih dari 99% siswa skor ujian hampir merupakan fungsi linear dari fitur ditambah pembulatan, sedangkan sekitar {pc(anr.persen,1)} siswa memperoleh skor jauh lebih tinggi daripada yang diindikasikan seluruh fitur. Definisi "anomali" ini memakai target sehingga hanya berfungsi sebagai alat diagnostik, bukan metrik operasional.

**Anomali tidak dapat diprediksi dari fitur.** *Area under the curve* untuk memprediksi status anomali dari 20 fitur hanya {f(auc['AUC_Regresi logistik'],2)} (regresi logistik) dan {f(auc['AUC_Random Forest'],2)} (Random Forest), setara tebakan acak. Dari {int(auc.n_uji)} uji asosiasi (numerik dan kategorikal), nilai p terkecil adalah {f(asc.p,3)} ({asc.variabel}), tidak lolos koreksi Bonferroni (ambang {f(auc.ambang_Bonferroni,4)}). Asal anomali tidak dapat dijelaskan dari data yang tersedia; konsisten dengan dugaan data sintetis, anomali ini kemungkinan berasal dari mekanisme pembangkitan atau galat entri yang tidak terekam.

**Dampak pada metrik.** Pada *test* terdapat {int(dec.loc[LR,'n_anomali_test'])} baris anomali ({pc(dec.loc[LR,'persen_baris_anomali'])} dari data) yang menyumbang {pc(dec.loc[LR,'persen_SSE_dari_anomali'])} dari total galat kuadrat model linear (Tabel 4). Pada baris non-anomali, model linear nyaris sempurna (RMSE {f(dec.loc[LR,'RMSE_normal'],2)}; R² {f(dec.loc[LR,'R2_normal'],3)}), sedangkan Random Forest jauh lebih lemah (RMSE {f(dec.loc[RF,'RMSE_normal'],2)}; R² {f(dec.loc[RF,'R2_normal'],2)}) karena pohon keputusan mengaproksimasi fungsi linear aditif dengan fungsi tangga. Model linear juga memiliki bias {f(dec.loc[LR,'bias_normal'],2)} poin pada baris normal karena anomali menggeser intersep metode kuadrat terkecil; regresi Huber menghilangkan bias ini ({f(dec.loc[HB,'bias_normal'],3)}) dan menurunkan MAE baris normal dari {f(dec.loc[LR,'MAE_normal'],3)} menjadi {f(dec.loc[HB,'MAE_normal'],3)}.

**Tabel 4.** Penguraian galat pada data *test*. "Normal" = baris non-anomali.

{md_table(t, [2.4, 1.6, 1, 1, 1, 1, 1, 1, 1])}
**Diagnostik residual.** Pada baris normal, residual model linear tidak miring (*skewness* {f(dg.loc['Regresi linear','skew_normal'],2)}) dan tidak berekor berat (kurtosis ekses {f(dg.loc['Regresi linear','kurtosis_ekses_normal'],2)}). Uji Breusch–Pagan menunjukkan heteroskedastisitas yang signifikan secara statistik (LM = {f(dg.loc['Regresi linear','BP_LM_normal'],1)}; p < 0,001), tetapi fitur hanya menjelaskan {pc(100*dg.loc['Regresi linear','BP_R2_normal'])} varians residual kuadrat sehingga dampak praktisnya kecil. Rata-rata residual per oktil `Attendance` dan `Hours_Studied` pada baris normal tidak menunjukkan pola kelengkungan (panel kanan gambar galat per segmen), sehingga asumsi linearitas dapat diterima.
{fig('fig14_residual_diagnostik.png', 'Diagnostik residual. Titik merah = baris anomali.', 92)}
**Galat per segmen.** Pada seluruh segmen demografis, bias model linear mendekati nol (|bias| ≤ {f(fbias[fbias.model==LR].bias_rata.abs().max(),2)} poin) dan MAE baris normal hampir sama ({f(min(sg_rows and [sg(d,g,'MAE_normal_LR') for d,g,_ in sg_rows]),2)} sampai {f(max(sg_rows and [sg(d,g,'MAE_normal_LR') for d,g,_ in sg_rows]),2)}). MAE total sedikit lebih tinggi pada siswa dengan kesulitan belajar ({f(sg('Kesulitan_belajar','Yes','MAE_LR'),2)} vs {f(sg('Kesulitan_belajar','No','MAE_LR'),2)}), tetapi perbedaan ini sebagian besar berasal dari proporsi anomali yang lebih tinggi pada kelompok itu ({pc(sg('Kesulitan_belajar','Yes','persen_anomali'),2)} vs {pc(sg('Kesulitan_belajar','No','persen_anomali'),2)}; selisih ini tidak signifikan setelah koreksi uji ganda). Sebaliknya, Random Forest memprediksi skor **terlalu tinggi secara sistematis** pada kelompok yang secara rata-rata berskor lebih rendah: bias {f(sg('Kesulitan_belajar','Yes','bias_RF'),2)} poin pada siswa berkesulitan belajar dan {f(sg('Akses_internet','No','bias_RF'),2)} poin pada siswa tanpa akses internet (nilai negatif = prediksi terlalu tinggi).

**Tabel 5.** Galat per segmen (prediksi *out-of-fold* seluruh data).

{md_table(s, [3, .8, 1, 1.2, 1.5, 1, 1])}{fig('fig15_error_segmen.png', 'Kiri: MAE per segmen. Kanan: rata-rata residual model linear per oktil pada baris normal (tidak ada pola kelengkungan).', 100)}
"""


def sec_hasil_faktor():
    top = imp.head(8).copy()
    t = pd.DataFrame([[r.fitur, r.dimensi, f(r.perm_LR_dR2, 3), f(r.perm_RF_dR2, 3), f"{f(r.beta_std,2)} {rng(r.beta_lo, r.beta_hi, 2)}"] for r in top.itertuples()],
                     columns=["Fitur", "Dimensi", "ΔR² acak (linear)", "ΔR² acak (RF)", "Koefisien terstandar [CI 95%]"])
    dd = dm.reset_index(); dt = pd.DataFrame([[r.dimensi, int(r.n_kolom), f(r.ablasi_LR_R2, 3), f(r.ablasi_RF_R2, 3), "-" if pd.isna(r.perm_LR_dR2) else f(r.perm_LR_dR2, 3)] for r in dd.itertuples()],
                                             columns=["Dimensi", "Kolom", "R² test: hanya dimensi ini (linear)", "R² test (RF)", "ΔR² bila dimensi diacak (linear)"])
    ns = imp[~imp.beta_signifikan].fitur.tolist()
    return f"""
### Kontribusi faktor (asosiasi prediktif, bukan sebab-akibat)

*Permutation importance* pada *test* menempatkan `Attendance` (penurunan R² {f(imp.iloc[0].perm_LR_dR2,2)} pada model linear dan {f(imp.iloc[0].perm_RF_dR2,2)} pada Random Forest) dan `Hours_Studied` ({f(imp.iloc[1].perm_LR_dR2,2)} dan {f(imp.iloc[1].perm_RF_dR2,2)}) jauh di atas faktor lain (Tabel 6). Pada model linear, kenaikan satu simpangan baku `Attendance` berasosiasi dengan +{f(imp.iloc[0].beta_std,2)} poin skor dan `Hours_Studied` dengan +{f(imp.iloc[1].beta_std,2)} poin. Faktor berikutnya (`Access_to_Resources`, `Previous_Scores`, `Parental_Involvement`, `Tutoring_Sessions`) memberi kontribusi satu orde lebih kecil (ΔR² {f(imp.iloc[2:6].perm_LR_dR2.min(),3)} sampai {f(imp.iloc[2:6].perm_LR_dR2.max(),3)}). {', '.join('`'+x+'`' for x in ns)} tidak memiliki koefisien yang berbeda dari nol. Peringkat dari kedua model sangat selaras (korelasi Spearman {f(rk.spearman_permLR_vs_permRF,2)}), dan peringkat importance bawaan (impuritas) Random Forest juga sejalan ({f(rk.spearman_permRF_vs_impuritasRF,2)}).

**Tabel 6.** Delapan fitur dengan kontribusi prediktif terbesar.

{md_table(t, [2.6, 2.4, 1.4, 1.4, 2.6])}
Pada tingkat dimensi (Tabel 7), model yang hanya memakai dimensi individual/akademik mencapai R² {f(dm.loc['Individual/akademik','ablasi_LR_R2'],2)} pada *test*, jauh di atas dimensi keluarga/sosial-ekonomi ({f(dm.loc['Keluarga/sosial-ekonomi','ablasi_LR_R2'],2)}) dan sekolah/lingkungan ({f(dm.loc['Sekolah/lingkungan','ablasi_LR_R2'],3)}), dibandingkan {f(dm.loc['Semua fitur','ablasi_LR_R2'],2)} untuk seluruh fitur. Tiga fitur (`Hours_Studied`, `Attendance`, `Previous_Scores`) saja sudah memberi R² {f(top3.LR_test_R2,2)}. Pola ini mengonfirmasi hasil EDA Tugas 2 (R² validasi silang 0,625; 0,077; dan 0,023). Pembagian kontribusi antardimensi bersifat tidak aditif karena dimensi saling melengkapi, sehingga angka ini dibaca sebagai urutan kepentingan, bukan persentase penjelasan.

**Tabel 7.** Ablasi dan *permutation importance* per dimensi (data *test*).

{md_table(dt, [2.4, .8, 2.4, 1.4, 2.4])}{fig('fig16_importance_fitur.png', 'Importance fitur: permutation importance (linear dan Random Forest) dan koefisien terstandar linear dengan CI bootstrap.', 100)}{fig('fig17_dimensi.png', 'Kontribusi per dimensi faktor.', 88)}
**Batas tafsir.** Seluruh angka di atas adalah asosiasi prediktif pada satu dataset observasional. Koefisien dan *importance* tidak boleh dibaca sebagai efek intervensi: misalnya, +{f(imp.iloc[0].beta_std,2)} poin per simpangan baku kehadiran tidak berarti bahwa mewajibkan kehadiran akan menaikkan skor sebesar itu. Tidak ada desain kausal (eksperimen, variabel instrumental, atau data longitudinal) dalam penelitian ini.
"""


def sec_hasil_sens():
    rows = []
    for v, lab in [("V0", "V0 Dasar (20 fitur)"), ("V1", "V1 + penanda missing"), ("V2", "V2 Latih tanpa baris diimputasi"), ("V3", "V3 Latih tanpa baris score_capped"),
                   ("V4a", "V4a Tanpa Gender"), ("V4b", "V4b Tanpa Gender, Learning_Disabilities, Family_Income"), ("V5", "V5 (diagnostik) Latih tanpa anomali")]:
        r = [lab]
        for m in ["Linear", "Huber"]:
            r += [f(V(v, m, "R2"), 3), f(V(v, m, "MAE"), 3), f(V(v, m, "MAE_normal"), 3)]
        rows.append(r)
    t = pd.DataFrame(rows, columns=["Varian", "R² linear", "MAE linear", "MAE normal linear", "R² Huber", "MAE Huber", "MAE normal Huber"])
    kk = kp.reset_index()
    return f"""
### Sensitivitas terhadap keputusan *cleaning* dan atribut

Keputusan *cleaning* Tugas 2 tidak memengaruhi kesimpulan (Tabel 8). Menambahkan penanda *missing* (V1), melatih tanpa {int(sv[sv.varian.str.startswith('V2')].iloc[0].n_latih)} baris yang tidak diimputasi (V2), atau menghapus baris `score_capped` (V3) mengubah MAE kurang dari 0,005 poin, sehingga imputasi modus dan pembatasan skor 101 dinilai aman. Menghapus `Gender` (V4a) juga tidak berdampak (MAE {f(V('V4a','Linear','MAE'),4)} vs {f(V('V0','Linear','MAE'),4)}). Sebaliknya, menghapus `Learning_Disabilities` dan `Family_Income` bersama `Gender` (V4b) menaikkan MAE dari {f(V('V0','Linear','MAE'),2)} menjadi {f(V('V4b','Linear','MAE'),2)} poin dan menurunkan R² dari {f(V('V0','Linear','R2'),2)} menjadi {f(V('V4b','Linear','R2'),2)}: kedua atribut itu membawa informasi yang nyata. Pelatihan tanpa anomali (V5, hanya diagnostik) menyamai kinerja Huber, menegaskan bahwa Huber sudah menyerap sebagian besar pengaruh anomali tanpa perlu mengetahuinya.

**Tabel 8.** Analisis sensitivitas pada data *test* yang sama.

{md_table(t, [4, 1, 1, 1.3, 1, 1, 1.3])}{fig('fig18_sensitivitas_seed.png', 'R² test sangat bergantung pada jumlah baris anomali di test (30 seed), sedangkan MAE jauh lebih stabil.', 88)}
### Pengelompokan siswa (K-Means)

Pemilihan k berdasarkan *silhouette* menghasilkan k = {int(kc.k)}, tetapi nilainya hanya {f(kc.silhouette,3)}, tidak lebih baik daripada data yang kolomnya diacak independen ({f(kc.silhouette_null,3)}), sehingga **tidak ada struktur klaster alami**. Klaster yang terbentuk hanya membelah siswa menurut `Parental_Education_Level` (rata-rata terstandar {f(kk.loc[0,'Parental_Education_Level'],2)} vs {f(kk.loc[1,'Parental_Education_Level'],2)}), tidak stabil (ARI antar-seed {f(kc.ARI_antar_seed_rata,2)}; antar-subsampel {f(kc.ARI_antar_subsampel_rata,2)}), dan hampir tidak berkaitan dengan skor (η² = {f(kc.eta2_klaster_test,4)} pada *test*). Sebagai perbandingan, segmen 2×2 berdasarkan median `Hours_Studied` dan `Attendance` (Tugas 2) menjelaskan η² = {f(kc.eta2_segmen2x2_test,3)} dari varians skor. Jawaban atas pertanyaan analitik 4: pengelompokan yang bermakna terhadap kinerja tidak muncul dari K-Means; pembedaan siswa lebih berguna bila didasarkan langsung pada kehadiran dan jam belajar.
{fig('fig19_klaster.png', 'K-Means: pemilihan k dibandingkan data teracak (kiri), profil klaster (tengah), dan Exam_Score per klaster pada test (kanan).', 100)}
"""


def sec_perbandingan():
    return f"""
### Perbandingan dengan teori dan penelitian terdahulu

**Kehadiran.** Meta-analisis Credé, Roch, dan Kieszczynka (2010) menemukan korelasi kehadiran dengan nilai kelas ρ = 0,44 (69 sampel, N = 21.195) pada mahasiswa. Pada dataset ini korelasi `Attendance` dengan `Exam_Score` lebih kuat (r = 0,58; ρ = 0,67 pada EDA Tugas 2). Arah temuan sejalan dengan literatur, tetapi besarnya melampaui rentang yang lazim pada data nyata, sehingga tidak boleh dijadikan estimasi efek kehadiran bagi populasi siswa mana pun.

**Capaian sebelumnya.** Cortez dan Silva (2008) menggunakan data dua sekolah menengah Portugal dan melaporkan bahwa akurasi prediksi yang baik tercapai bila nilai periode pertama dan/atau kedua tersedia, meskipun fitur lain (jumlah absen, pekerjaan dan pendidikan orang tua, konsumsi alkohol) juga relevan. Pada dataset ini `Previous_Scores` hanya berkontribusi kecil (ΔR² {f(imp[imp.fitur=='Previous_Scores'].perm_LR_dR2.iloc[0],3)}; korelasi 0,18), berlawanan dengan pola bahwa capaian sebelumnya merupakan prediktor kuat pada data pendidikan nyata. Ini menambah indikasi bahwa data bersifat sintetis (untuk pembahasan penggunaan data sintetis, lihat Jordon dkk., 2022).

**Faktor keluarga dan sosial-ekonomi.** Sirin (2005) menyimpulkan hubungan sedang hingga kuat antara status sosial-ekonomi dan capaian akademik, dan tinjauan sistematis Long dan Chen (2025) menempatkan pendidikan, pendapatan, dan keterlibatan orang tua sebagai faktor penting. Pada dataset ini dimensi keluarga hanya menjelaskan R² {f(dm.loc['Keluarga/sosial-ekonomi','ablasi_LR_R2'],2)} dibandingkan {f(dm.loc['Individual/akademik','ablasi_LR_R2'],2)} untuk dimensi individual; `Family_Income` memiliki korelasi hanya 0,10 dengan skor. Arah efeknya sesuai (lebih tinggi, lebih baik) namun besarnya jauh lebih kecil daripada yang dilaporkan literatur; tinjauan Long dan Chen (2025) juga mencatat bahwa dimensi individual (motivasi, efikasi diri) berpengaruh, sehingga dominasi dimensi individual di sini tidak bertentangan, hanya lebih ekstrem.

**Faktor sekolah.** Glassow dan Jerrim (2022) menelaah dengan data TIMSS selama dua puluh tahun apakah siswa dari latar sosial-ekonomi berbeda memperoleh akses yang tidak setara terhadap guru berkualifikasi. Pertanyaan itu berada pada tingkat sistem pendidikan dan tidak dapat diuji pada dataset ini: atribut sekolah tidak memiliki identitas sekolah sehingga pengaruh antarsekolah tidak dapat dipisahkan, dan `Teacher_Quality` hanya memberi ΔR² {f(imp[imp.fitur=='Teacher_Quality'].perm_LR_dR2.iloc[0],3)}.

**Metode.** Keunggulan model linear atas *Random Forest* pada data ini menyiratkan bahwa hubungan dalam data bersifat aditif dan linear; dalam situasi demikian model nonlinear fleksibel tidak memberi manfaat tambahan dan justru kehilangan presisi (Breiman, 2001, menekankan bahwa kekuatan hutan acak terletak pada interaksi dan nonlinearitas yang tidak ada di sini). Temuan bahwa peringkat *permutation importance* dan impuritas cukup sejalan (ρ = {f(rk.spearman_permRF_vs_impuritasRF,2)}) wajar karena prediktor nyaris tidak berkorelasi; bias importance impuritas yang dilaporkan Strobl dkk. (2007) lebih menonjol bila prediktor berbeda dalam jumlah kategori atau skala pengukuran.
"""


RISK = [
    ("Privasi", "Dataset publik (CC0) tanpa nama, alamat, atau ID asli. Namun kombinasi atribut demografis dapat bersifat unik.",
     "Dengan 8 atribut (Gender, School_Type, Family_Income, Parental_Education_Level, Distance_from_Home, Learning_Disabilities, Internet_Access, Extracurricular_Activities) terdapat {n1} siswa unik (k = 1) dan {p5} baris dengan k < 5; dengan 3 atribut dasar k minimum = {k3}.",
     "Tidak menggabungkan data dengan sumber lain; tidak mempublikasikan data baru di luar CC0 asli; bila diterapkan pada data sekolah nyata, hanya pakai atribut yang diperlukan dan agregasi minimum 10 siswa.", "Rendah (data publik); Sedang bila dipakai pada data nyata"),
    ("Keamanan", "Repositori publik; integritas data dan lingkungan.", "Tidak ada kredensial, token, atau data pribadi di repositori; berkas mentah diverifikasi SHA-256; model tidak disimpan (dibuat ulang dari seed).",
     "Verifikasi checksum pada setiap pengunduhan; versi paket dicatat pada `params.json` dan `requirements.txt`; tidak ada pengambilan data otomatis tanpa verifikasi.", "Rendah"),
    ("Bias data", "Asal dan metode pengumpulan data tidak diketahui; indikasi data sintetis.", "Korelasi antarprediktor ≈ 0; model linear menjelaskan > 98% varians pada 99% baris; capaian sebelumnya lemah dibanding literatur nyata; {n_an} skor anomali tak terjelaskan.",
     "Semua kesimpulan dibatasi pada dataset ini; tidak ada generalisasi ke populasi siswa (termasuk Indonesia); anomali tetap dilaporkan dan tidak dibuang.", "Tinggi (tidak dapat dihilangkan)"),
    ("Fairness: bias prediksi", "Random Forest memprediksi skor terlalu tinggi bagi kelompok yang secara rata-rata berskor rendah.", "Bias RF: berkesulitan belajar {b1} poin; tanpa akses internet {b2} poin; jarak jauh {b3} poin; pendapatan rendah {b4} poin. Model linear: tidak ada bias signifikan pada seluruh kelompok.",
     "Pilih model linear/Huber sebagai model yang direkomendasikan; pantau bias rata-rata per kelompok sebelum penggunaan.", "Rendah (model linear); Sedang (bila RF dipakai)"),
    ("Fairness: *fairness through unawareness*", "Membuang atribut sensitif dari model tidak otomatis lebih adil.", "Tanpa `Learning_Disabilities` dan `Family_Income`, selisih TPR kelas Rendah antarkelompok naik dari {g1} menjadi {g2} (disabilitas) dan dari {g3} menjadi {g4} (pendapatan); MAE naik {mae_up} poin.",
     "Pertahankan atribut tersebut dalam model dan audit hasilnya per kelompok; hanya `Gender` yang aman dibuang (tanpa biaya kinerja).", "Sedang"),
    ("Penyalahgunaan", "Skor/label dipakai untuk menyeleksi, memeringkat, menolak, atau menyalahkan siswa, keluarga, atau guru; tafsir kausal ('naikkan kehadiran, nilai naik').", "Laju prediksi 'Rendah' lebih tinggi pada kelompok yang aktualnya memang lebih sering Rendah (mis. berkesulitan belajar: {r1}); korelasi bukan kausal.",
     "Gunakan hanya untuk menandai kebutuhan dukungan dengan keputusan akhir oleh manusia; larang penggunaan untuk seleksi atau evaluasi individu; cantumkan peringatan non-kausal pada setiap laporan.", "Sedang"),
    ("Pihak terdampak", "Siswa (khususnya berkesulitan belajar, tanpa akses internet, rumah jauh, pendapatan rendah); orang tua; guru; sekolah dan pembuat kebijakan; peneliti yang memakai ulang hasil.", "Kelompok yang paling sering ditandai 'Rendah' adalah kelompok rentan; kesalahan menandai/melewatkan berdampak langsung pada akses dukungan.",
     "Libatkan guru dan konselor dalam interpretasi; sediakan jalur keberatan; laporkan metrik per kelompok.", "Sedang"),
]


def sec_risiko():
    p = priv.set_index("skenario").iloc[:, :]; s3, s1 = priv.iloc[2], priv.iloc[0]
    b1, b2, b3, b4 = fb(RF, "Learning_Disabilities", "Yes", "bias_rata"), fb(RF, "Internet_Access", "No", "bias_rata"), fb(RF, "Distance_from_Home", "Far", "bias_rata"), fb(RF, "Family_Income", "Low", "bias_rata")
    ctx = dict(n1=int(s3.n_baris_unik_k1), p5=pc(s3.persen_baris_k_kurang_5), k3=int(s1.k_minimum), n_an=n_an, b1=f(b1, 2), b2=f(b2, 2), b3=f(b3, 2), b4=f(b4, 2),
               g1=f(fg(LOGI, "Learning_Disabilities", "gap_TPR_Rendah"), 3), g2=f(fg(LOGI3, "Learning_Disabilities", "gap_TPR_Rendah"), 3), g3=f(fg(LOGI, "Family_Income", "gap_TPR_Rendah"), 3),
               g4=f(fg(LOGI3, "Family_Income", "gap_TPR_Rendah"), 3), mae_up=f(V("V4b", "Linear", "MAE") - V("V0", "Linear", "MAE"), 2),
               r1=pc(100 * fcls[(fcls.model == LOGI) & (fcls.atribut == "Learning_Disabilities") & (fcls.kelompok == "Yes")].laju_Rendah_prediksi.iloc[0]) + " diprediksi Rendah vs " + pc(100 * fcls[(fcls.model == LOGI) & (fcls.atribut == "Learning_Disabilities") & (fcls.kelompok == "No")].laju_Rendah_prediksi.iloc[0]))
    t = pd.DataFrame([[a, b, c.format(**ctx), d, e] for a, b, c, d, e in RISK], columns=["Area", "Risiko", "Bukti dari analisis", "Mitigasi", "Risiko residual"])
    gr = []
    for a, lab in [("Gender", "Gender"), ("Family_Income", "Pendapatan keluarga"), ("Learning_Disabilities", "Kesulitan belajar"), ("Internet_Access", "Akses internet"), ("Distance_from_Home", "Jarak rumah")]:
        gr.append([lab, f"{f(fg(LOGI, a, 'gap_TPR_Rendah'),3)} {rng(fg(LOGI, a, 'gap_TPR_lo'), fg(LOGI, a, 'gap_TPR_hi'))}", f"{f(fg(LOGI3, a, 'gap_TPR_Rendah'),3)} {rng(fg(LOGI3, a, 'gap_TPR_lo'), fg(LOGI3, a, 'gap_TPR_hi'))}",
                   f"{f(fg(RFC, a, 'gap_TPR_Rendah'),3)} {rng(fg(RFC, a, 'gap_TPR_lo'), fg(RFC, a, 'gap_TPR_hi'))}", f(fg(LOGI, a, "gap_laju_prediksi"), 3)])
    gt = pd.DataFrame(gr, columns=["Atribut", "Selisih TPR Rendah: logistik semua fitur [CI]", "Logistik tanpa Gender, Disabilitas, Pendapatan [CI]", "Random Forest [CI]", "Selisih laju prediksi Rendah (logistik)"])
    return f"""
### Penilaian privasi, keamanan, bias, fairness, penyalahgunaan, dan residual risk

**Skenario penggunaan yang dinilai.** Model dibayangkan membantu sekolah menandai siswa berkinerja Rendah agar mendapat dukungan tambahan. Kesalahan yang paling merugikan adalah siswa Rendah yang tidak ditandai (*false negative*) dan penggunaan label untuk menyeleksi atau menstigma. Penilaian ini bersifat analitis pada dataset publik; penggunaan pada data sekolah nyata memerlukan penilaian terpisah.

**Fairness.** Regresi logistik dengan seluruh fitur menandai siswa Rendah dengan *recall* ≥ {f(fcls[fcls.model==LOGI].TPR_Rendah.min(),2)} pada **setiap** kelompok yang diuji, dan selisih TPR antarkelompok kecil (≤ {f(fgap[fgap.model==LOGI].gap_TPR_Rendah.max(),3)}; Tabel 9). Laju prediksi "Rendah" berbeda antarkelompok (selisih hingga {f(fgap[fgap.model==LOGI].gap_laju_prediksi.max(),2)}), tetapi mengikuti laju aktual masing-masing kelompok; perbedaan ini mencerminkan perbedaan skor pada data, bukan kesalahan model, namun tetap berisiko menstigma bila dipakai untuk menyortir siswa. Dua temuan penting: (1) **membuang atribut sensitif justru memperburuk keadilan** — tanpa `Learning_Disabilities` dan `Family_Income`, selisih TPR membengkak ({f(fg(LOGI3,'Learning_Disabilities','gap_TPR_Rendah'),3)} untuk disabilitas), artinya siswa Rendah dengan kesulitan belajar lebih sering terlewat; (2) Random Forest memiliki selisih TPR lebih besar dan bias prediksi skor terlalu tinggi pada kelompok rentan (Tabel 10). Hardt dkk. (2016) telah menunjukkan bahwa menghapus atribut sensitif tidak menjamin keadilan karena atribut lain dapat menjadi proksi; temuan di sini menambahkan bahwa penghapusan juga menurunkan *recall* kelompok yang bersangkutan. Pola ini selaras dengan peringatan Baker dan Hawn (2022) bahwa bias algoritmik pada kelompok status sosial-ekonomi dan disabilitas kurang terstudi dan sering tersembunyi di balik metrik agregat.

**Tabel 9.** Kesenjangan antarkelompok pada klasifikasi `Performance_Level` (prediksi *out-of-fold*, 6.607 siswa; selisih maksimum − minimum antarkelompok; CI 95% bootstrap).

{md_table(gt, [1.6, 2.4, 2.6, 2.2, 1.6])}
**Tabel 10.** Bias rata-rata regresi per kelompok (aktual − prediksi, poin skor; negatif = diprediksi terlalu tinggi).

{md_table(pd.DataFrame([[lab, int(fb(LR, a, g, 'n')), f"{f(fb(LR,a,g,'bias_rata'),2)} {rng(fb(LR,a,g,'bias_lo'), fb(LR,a,g,'bias_hi'),2)}", f"{f(fb(RF,a,g,'bias_rata'),2)} {rng(fb(RF,a,g,'bias_lo'), fb(RF,a,g,'bias_hi'),2)}"] for a, g, lab in
 [("Learning_Disabilities", "Yes", "Berkesulitan belajar"), ("Internet_Access", "No", "Tanpa akses internet"), ("Distance_from_Home", "Far", "Rumah jauh"), ("Family_Income", "Low", "Pendapatan rendah"), ("Family_Income", "High", "Pendapatan tinggi"), ("Gender", "Female", "Perempuan"), ("Gender", "Male", "Laki-laki")]],
 columns=["Kelompok", "n", "Bias regresi linear [CI 95%]", "Bias Random Forest [CI 95%]"]), [2.4, .7, 2.6, 2.6])}{fig('fig20_fairness.png', 'Kiri: bias regresi per kelompok. Kanan: siswa Rendah yang berhasil ditandai (TPR) per kelompok.', 100)}
**Tabel 11.** Register risiko dan risiko residual.

{md_table(t, [1.3, 2.2, 3.2, 3.2, 1.4])}
**Risiko residual secara keseluruhan.** Setelah mitigasi, risiko yang tidak dapat dihilangkan adalah (a) ketidakpastian asal data (tinggi) sehingga hasil tidak dapat dipakai untuk keputusan nyata, (b) potensi stigma dari label "Rendah" (sedang), dan (c) keunikan kombinasi atribut jika data nyata dipakai (sedang). Rekomendasi penggunaan: model linear/Huber dengan seluruh fitur, sebagai alat pendukung keputusan oleh manusia, dengan audit per kelompok sebelum dan sesudah penerapan.
"""


def sec_keputusan():
    return f"""
### Keputusan model dan keterbatasan

**Keputusan model.** (1) Model regresi yang direkomendasikan adalah regresi linear (atau Huber bila MAE yang diutamakan); Random Forest dipertahankan sebagai pembanding karena kalah pada RMSE, MAE, bias antarkelompok, dan kesederhanaan. (2) Seluruh 20 fitur dipertahankan; hanya `Gender` yang dapat dibuang tanpa biaya, tetapi dipertahankan agar audit fairness tetap dapat dilakukan. (3) Baris anomali tidak dibuang dan tidak diperbaiki karena asalnya tidak dapat diverifikasi; dampaknya ditangani melalui pelaporan MAE/median selain R² dan model Huber. (4) K-Means tidak dipakai sebagai dasar segmentasi.

**Keterbatasan.** (a) Data kemungkinan sintetis; temuan tidak dapat digeneralisasi (lihat risiko "Bias data"). (b) R² pada *test* sensitif terhadap jumlah anomali sehingga perbandingan antarpenelitian harus memakai MAE/median galat dan CI. (c) Definisi anomali memakai target dan hanya untuk diagnostik. (d) Cut-point `Performance_Level` dihitung dari seluruh data (Tugas 2). (e) Satu *seed* dipakai untuk eksperimen utama; kestabilan terhadap *seed* pembagian hanya diuji untuk model linear dan Huber (RF memakai validasi silang). (f) Tidak ada desain kausal; seluruh hasil adalah asosiasi. (g) Evaluasi fairness terbatas pada atribut yang tersedia dan tidak mencakup ras, etnis, atau wilayah.
"""


REFS = """
- Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education, 32*(4), 1052–1092. https://doi.org/10.1007/s40593-021-00285-9
- Breiman, L. (2001). Random forests. *Machine Learning, 45*(1), 5–32. https://doi.org/10.1023/A:1010933404324
- Cortez, P., & Silva, A. M. G. (2008). Using data mining to predict secondary school student performance. Dalam A. Brito & J. Teixeira (Ed.), *Proceedings of 5th Future Business Technology Conference* (hlm. 5–12). EUROSIS-ETI.
- Credé, M., Roch, S. G., & Kieszczynka, U. M. (2010). Class attendance in college: A meta-analytic review of the relationship of class attendance with grades and student characteristics. *Review of Educational Research, 80*(2), 272–295. https://doi.org/10.3102/0034654310362998
- Glassow, L. N., & Jerrim, J. (2022). Is inequitable teacher sorting on the rise? Cross-national evidence from 20 years of TIMSS. *Large-scale Assessments in Education, 10*(1), Artikel 6. https://doi.org/10.1186/s40536-022-00125-9
- Hardt, M., Price, E., & Srebro, N. (2016). Equality of opportunity in supervised learning. *Advances in Neural Information Processing Systems, 29*, 3315–3323.
- Huber, P. J. (1964). Robust estimation of a location parameter. *The Annals of Mathematical Statistics, 35*(1), 73–101.
- Jordon, J., Szpruch, L., Houssiau, F., Bottarelli, M., Cherubin, G., Maple, C., Cohen, S. N., & Weller, A. (2022). Synthetic data – what, why and how? *arXiv:2205.03257*. https://doi.org/10.48550/arXiv.2205.03257
- Lainguyn123. (2026). *Student Performance Factors* [Dataset]. Kaggle. https://www.kaggle.com/datasets/lainguyn123/student-performance-factors (CC0 1.0; diakses 6 September 2026).
- Long, W., & Chen, C. J. (2025). Factors affecting student academic performance: A systematic review. *International Journal on Studies in Education, 7*(1), 1–47.
- Pedregosa, F., Varoquaux, G., Gramfort, A., dkk. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
- Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. *Journal of Computational and Applied Mathematics, 20*, 53–65.
- Sirin, S. R. (2005). Socioeconomic status and academic achievement: A meta-analytic review of research. *Review of Educational Research, 75*(3), 417–453. https://doi.org/10.3102/00346543075003417
- Strobl, C., Boulesteix, A.-L., Zeileis, A., & Hothorn, T. (2007). Bias in random forest variable importance measures: Illustrations, sources and a solution. *BMC Bioinformatics, 8*, 25. https://doi.org/10.1186/1471-2105-8-25
"""
