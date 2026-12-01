"""Dokumen Tugas 4 tambahan: README final, refleksi, laporan uji reproduksibilitas, dan slide presentasi."""
import json, os, subprocess
import pandas as pd
from docs_common import *
import docs_sections as S

T4 = ROOT / "docs" / "milestones" / "tugas-4"; PRES = ROOT / "presentation"; PRES.mkdir(exist_ok=True)
FILE = f"{NIM}_{NAMA.replace(' ', '_')}_Kelompok{KEL}"
LRm, RFm = mt.loc[S.LR], mt.loc[S.RF]
RR = json.loads((T4 / "repro_run.json").read_text()); chk = pd.read_csv(TAB / "t4_uji_reproduksi.csv")
ntab = int(((chk.jenis == "tabel") & (chk.status == "SAMA")).sum()); ntab_all = int((chk.jenis == "tabel").sum())
tot = sum(RR["waktu_detik"].values())

# ---------------- README ----------------
readme = f"""# Analisis Faktor Performa Akademik Siswa — Student Performance Factors

Proyek akhir **Pengantar Big Data** (Sistem Informasi, Universitas Singaperbangsa Karawang), **Kelompok 06**:
Muhamad Fahri Ilham (2410631250016) dan Ayyubi Wibowo Sentosa (2410631250043).

Satu penelitian yang konsisten dari proposal sampai artikel: faktor apa yang berasosiasi dengan skor ujian siswa, seberapa akurat modelnya,
dan apa risiko bias dan penyalahgunaannya. Artikel final: [`article/`](article/).

## Temuan utama
- Regresi linear mengungguli Random Forest pada data *test* ({S.nte} siswa): MAE {f(LRm.MAE,2)} vs {f(RFm.MAE,2)} poin; RMSE {f(LRm.RMSE,2)} vs {f(RFm.RMSE,2)}.
- {S.n_an} dari 6.607 skor ({pc(S.anr.persen,2)}) +{f(S.anr.residual_min,0)} sampai +{f(S.anr.residual_maks,0)} poin di atas prediksi dan tidak dapat dijelaskan fitur; mereka membuat R² tidak stabil.
- `Attendance` dan `Hours_Studied` mendominasi; dimensi individual ≫ keluarga ≫ sekolah. K-Means tidak menemukan klaster alami.
- Membuang atribut sensitif (`Learning_Disabilities`, `Family_Income`) memperburuk keadilan klasifikasi; Random Forest memprediksi skor siswa rentan terlalu tinggi.
- Data kemungkinan **sintetis**; semua hasil adalah asosiasi, bukan sebab-akibat, dan tidak berlaku untuk populasi siswa tertentu.

## Sumber data
*Student Performance Factors*, Kaggle (lainguyn123): https://www.kaggle.com/datasets/lainguyn123/student-performance-factors — CC0 1.0 Universal.
Atribusi dicantumkan sebagai praktik baik. SHA-256 berkas mentah: `{P['versi_data_sha256_raw']}` (`data/raw/acquisition_log.json`).

## Struktur
```
data/raw/            CSV asli (tidak diedit) + acquisition_log.json
data/processed/      student_performance_clean.csv, student_performance_model_ready.csv, split_assignment.csv
src/                 01-05 akuisisi/profiling/cleaning/EDA/kamus data (Tugas 2); 07-14 pemodelan, evaluasi, risiko (Tugas 3); 15-18 pembuat dokumen (Tugas 3-4)
tables/ figures/     keluaran analisis (CSV, PNG); tables/t4_uji_reproduksi.csv = hasil uji reproduksibilitas
article/             artikel final: artikel.md (sumber) dan ArtikelFinal_*.pdf
presentation/        Presentasi_Kelompok06.pdf (+ sumber)
docs/                kamus data, catatan cleaning, revisi Tugas 1-2, templates/, milestones/tugas-1 ... tugas-4
run_all.sh           menjalankan seluruh pipeline dari data mentah
requirements*.txt    dependensi (lock = versi yang dipakai untuk hasil di artikel)
LICENSE              MIT untuk kode dan dokumen; dataset tetap CC0
```

## Cara menjalankan (dari lingkungan kosong)
```bash
git clone {REPO}.git && cd big-data-kelompok-06-tugas2
python -m venv .venv && source .venv/bin/activate        # Windows: .venv\\Scripts\\activate
pip install -r requirements-lock.txt
bash run_all.sh        # ± {tot // 60 + 1} menit pada 1 inti CPU; tabel, figur, dan (bila ada pandoc + xelatex) PDF dibuat ulang
```
Seluruh eksperimen memakai *seed* 42; semua perubahan terhadap data mentah dilakukan lewat kode (berkas di `data/raw/` tidak boleh diedit manual).
Pembuatan PDF opsional: butuh `pandoc` dan `xelatex` (font DejaVu). Verifikasi hasil: salin repositori ke dua folder, jalankan `run_all.sh` di salah satunya, lalu
`python src/17_check_repro.py <folder_referensi> <folder_jalan_ulang>`.

## Ketersediaan
Data dan kode tersedia di repositori ini. Rilis: `tugas-1`, `tugas-2`, `tugas-3`, `final`.
"""
(ROOT / "README.md").write_text(readme, encoding="utf-8")

# ---------------- Laporan uji reproduksibilitas ----------------
wt = pd.DataFrame([[k, v] for k, v in RR["waktu_detik"].items()] + [["TOTAL", tot]], columns=["Skrip", "Detik"])
cs = chk.groupby(["jenis", "status"]).size().reset_index(name="jumlah")
ms = pd.DataFrame([[m["masalah"], m["penyebab"], m["perbaikan"], m["status"]] for m in RR["masalah"]], columns=["Masalah", "Penyebab", "Perbaikan", "Status"])
rep = f"""---
title: "Laporan Singkat Uji Reproduksibilitas"
subtitle: "Kelompok 06 — Pengantar Big Data"
---

## 1. Tujuan dan prosedur

Menguji apakah seluruh hasil (tabel, data terolah, parameter) dapat dihasilkan ulang dari data mentah dan kode pada repositori {REPO}, hanya dengan mengikuti README. Prosedur: (1) membuat direktori kosong yang hanya berisi `data/raw/`, `src/`, `docs/templates/`, dan berkas dependensi; (2) menjalankan skrip berurutan (`run_all.sh`); (3) membandingkan seluruh keluaran dengan keluaran referensi memakai `src/17_check_repro.py` (tabel: selisih numerik maksimum < 10⁻⁹; data terolah: SHA-256; parameter: kesamaan isi).

## 2. Uji A — jalan ulang dari direktori kosong (sudah dilakukan)

Penguji: {RR['penguji']}. Mesin: {RR['mesin']}; Python {RR['python']}; versi paket sesuai `requirements-lock.txt`.

**Hasil perbandingan.** {ntab} dari {ntab_all} tabel identik; seluruh berkas data terolah, data mentah, dan `params.json` identik; jumlah gambar sama.

{md_table(cs.rename(columns={'jenis':'Jenis','status':'Status','jumlah':'Jumlah'}), [2,1,1])}
**Waktu jalan** (1 inti CPU): total {tot} detik (±{tot // 60 + 1} menit).

{md_table(wt, [3,1])}
**Masalah yang ditemukan dan diperbaiki.**

{md_table(ms, [3,3,3,2])}
## 3. Uji B — jalan ulang oleh anggota kedua (**belum dilakukan; wajib diisi**)

Uji A dilakukan oleh penulis kode pada mesin yang sama dengan pengembangan, sehingga belum membuktikan bahwa README cukup bagi orang lain. Tugas 4 mensyaratkan uji oleh anggota yang bukan penulis utama kode. **Muhamad Fahri Ilham** menjalankan satu perintah pada mesin sendiri (Git Bash, Linux, atau macOS; butuh Python 3.10+ dan git):

```bash
curl -O https://raw.githubusercontent.com/fchrylhm/big-data-kelompok-06-tugas2/main/uji_reproduksi_anggota2.sh
bash uji_reproduksi_anggota2.sh
```

Skrip meng-*clone* repositori dua kali (A = referensi, B = salinan uji), membuat lingkungan virtual, memasang `requirements-lock.txt`, menjalankan `run_all.sh` pada B, lalu membandingkannya dengan A, dan menulis berkas `hasil_uji_B.md`. Tempelkan tabel dari berkas itu **menggantikan tabel di bawah** (dan isi dua baris terakhir secara manual bila ada catatan), lalu bangun ulang PDF ini (`python src/18_build_t4_extra.py`) atau cukup unggah tabelnya pada laporan.

| Item | Hasil (diisi penguji) |
|:----------|:------------------------------|
| Tanggal dan penguji | |
| Sistem operasi, Python, jumlah inti CPU | |
| Instalasi `pip install` berhasil? | |
| `bash run_all.sh` selesai tanpa galat? Waktu? | |
| Hasil `17_check_repro.py` (jumlah berkas SAMA / BEDA) | |
| Masalah path, dependensi, atau parameter yang ditemui | |
| Perbaikan yang dilakukan | |

Bila angka berbeda pada perangkat lain, penyebab yang paling mungkin adalah versi pustaka (gunakan `requirements-lock.txt`), jumlah inti CPU pada `n_jobs=-1` (hasil pohon acak tetap deterministik karena `random_state`), atau pembulatan numerik; catat selisih maksimumnya.

## 4. Kesimpulan sementara

Pipeline deterministik pada lingkungan yang sama dan tidak bergantung pada jaringan (data mentah sudah ada di repositori). Dua masalah reproduksibilitas nyata ditemukan dan diperbaiki melalui uji ini (path relatif dan nama berkas non-deterministik). Klaim reproduksibilitas lintas mesin baru dapat dinyatakan setelah Uji B diisi.
"""
(T4 / "laporan_reproduksibilitas.md").write_text(rep, encoding="utf-8"); pandoc(T4 / "laporan_reproduksibilitas.md", T4 / "Laporan_Reproduksibilitas_Kelompok06.pdf")

# ---------------- Refleksi ----------------
ref = f"""---
title: "Laporan Kontribusi dan Refleksi"
subtitle: "{NAMA} ({NIM}) — Kelompok {KEL}"
---

## 1. Kontribusi pribadi

| Tugas | Kontribusi saya |
|:-----|:--------------------------------------------------------------|
| 1 | Menyusun Justifikasi Dataset (alasan pemilihan, bias, sensitivitas, izin redistribusi), rencana Metodologi, Tinjauan Pustaka faktor sosial-ekonomi, jadwal kerja, dan draf LICENSE. |
| 2 | Meninjau hasil profiling kualitas data, menyepakati aturan *cleaning* bersama Muhamad Fahri Ilham, dan memeriksa hasil EDA serta revisi Tugas 1. |
| 3 | Merancang protokol evaluasi (split 70/15/15, seed 42, tanpa kebocoran), membangun baseline dan Random Forest, *error analysis*, sensitivitas, *importance*, K-Means, serta penilaian risiko dan *fairness*. |
| 4 | Menyatukan Tugas 1--3 menjadi artikel, menjalankan uji jalan ulang dari direktori kosong, menyusun laporan reproduksibilitas dan presentasi. |

Pembagian dengan rekan satu kelompok: Muhamad Fahri Ilham memegang akuisisi, profiling, *cleaning*, dan EDA (pipeline data); saya melanjutkan ke pemodelan, evaluasi, risiko, dan penulisan akhir. Kami saling meninjau hasil sebelum setiap rilis.

## 2. Refleksi

**Yang paling mengubah cara saya bekerja.** Awalnya saya mengira R² adalah ukuran utama kualitas model. Ternyata untuk model yang sama R² berpindah dari {f(mv.loc[S.LR,'R2'],2)} (*validation*) ke {f(LRm.R2,2)} (*test*) hanya karena {int(dec.loc[S.LR,'n_anomali_test'])} siswa dengan skor melonjak jatuh ke *test*, padahal MAE-nya stabil di sekitar {f(LRm.MAE,2)} poin. Saya belajar menguraikan galat sebelum menyimpulkan, dan melaporkan interval ketidakpastian, bukan satu angka.

**Model sederhana patut dihormati.** Random Forest yang saya anggap "lebih canggih" kalah dari regresi linear. Itu bukan kegagalan; itu informasi tentang data (hubungannya linear dan aditif, kemungkinan sintetis). Baseline yang kuat menyelamatkan saya dari kesimpulan yang salah.

**Fairness tidak sesederhana membuang kolom sensitif.** Saya semula berasumsi membuang `Learning_Disabilities` dan `Family_Income` akan membuat model lebih adil. Hasilnya sebaliknya: siswa Rendah yang berkesulitan belajar lebih sering terlewat (selisih TPR {f(S.fg(S.LOGI,'Learning_Disabilities','gap_TPR_Rendah'),3)} menjadi {f(S.fg(S.LOGI3,'Learning_Disabilities','gap_TPR_Rendah'),3)}). Audit per kelompok lebih jujur daripada "kebutaan" terhadap atribut.

**Reproduksibilitas menemukan bug nyata.** Saat menjalankan pipeline dari direktori kosong, `04_eda.py` gagal karena path relatif yang hanya bekerja dari akar repositori. Masalah seperti ini tidak terlihat oleh penulisnya; karena itu uji oleh orang lain penting.

**Hati-hati dengan sumber.** Draf Tinjauan Pustaka Tugas 1 menyebut beberapa studi tanpa judul; ketika saya menelusurinya, satu studi tidak dapat saya temukan sehingga tidak saya sitasi. Sitasi harus dapat diperiksa.

## 3. Kesulitan dan cara mengatasinya

- *Hasil yang tidak sesuai harapan* (Random Forest kalah; K-Means tidak menemukan klaster): saya melaporkannya apa adanya dan mencari penjelasan melalui uji tambahan (residual, AUC anomali, pembanding data teracak).
- *Kebocoran data*: `Performance_Level` dan `score_capped` diturunkan dari target sehingga dikeluarkan dari fitur; standardisasi dipindah ke dalam *pipeline*.
- *Ruang lingkup yang membengkak*: saya membatasi analisis tambahan pada yang menjawab pertanyaan penelitian atau risiko.

## 4. Yang akan saya lakukan berbeda

Memasukkan uji jalan ulang oleh anggota lain sejak Tugas 2 (bukan di akhir), menyusun daftar pustaka terverifikasi sejak Tugas 1, dan mencari dataset pembanding yang nyata untuk menguji apakah temuan bertahan di luar data yang kemungkinan sintetis.

## 5. Penggunaan alat bantu AI

Saya menggunakan asisten AI (Claude, Anthropic) untuk membantu menyusun kode analisis, dokumen, dan draf naskah. Keputusan analitik, hasil, dan isi akhir saya periksa dan saya pertanggungjawabkan; seluruh angka pada dokumen dihasilkan dari kode di repositori.

## 6. Tautan

Repositori: {REPO} — rilis `final`: {URL_FINAL}
"""
(T4 / "refleksi.md").write_text(ref, encoding="utf-8"); pandoc(T4 / "refleksi.md", T4 / f"Refleksi_{NIM}.pdf")

# ---------------- Presentasi (beamer) ----------------
tbl = pd.DataFrame([[n, f(mt.loc[m, "RMSE"], 2), f(mt.loc[m, "MAE"], 2), f(mt.loc[m, "R2"], 2)] for n, m in [("Rata-rata", S.DU), ("Regresi linear", S.LR), ("Huber", S.HB), ("Random Forest", S.RF)]], columns=["Model", "RMSE", "MAE", "R²"])
sl = f"""---
title: "Analisis Faktor Performa Akademik Siswa"
subtitle: "Regresi, klasifikasi, dan penilaian risiko pada Student Performance Factors"
author: "Muhamad Fahri Ilham · Ayyubi Wibowo Sentosa — Kelompok 06"
date: "Pengantar Big Data · Sistem Informasi · UNSIKA · 2026"
---

## Masalah dan pertanyaan penelitian

- Sekolah sulit menentukan **faktor mana** yang benar-benar berasosiasi dengan skor ujian
- Metrik agregat (R²) dan model "pintar" dapat menyesatkan; model penanda siswa berisiko bias
- **RQ1** faktor terkuat? **RQ2** sosial-ekonomi vs individual? **RQ3** seberapa akurat regresi? **RQ4** ada kelompok siswa bermakna?
- Tambahan: risiko privasi, bias, dan penyalahgunaan

## Data

- *Student Performance Factors* (Kaggle, CC0): **6.607 siswa**, 19 prediktor + `Exam_Score`
- Dimensi: individual (10), keluarga (5), sekolah (4); *cross-sectional*
- Kualitas: 229 baris kosong (3,47%), 0 duplikat, 1 skor 101 → dibatasi 100
- Korelasi antarprediktor ≈ 0 → **indikasi data sintetis** → hasil = asosiasi pada dataset ini

## Rancangan evaluasi

- Split **70/15/15**, stratifikasi, seed 42; tuning hanya di *validation*; *test* dipakai sekali
- Baseline: rata-rata, **regresi linear**; lanjutan: **Random Forest**; tambahan: Huber, logistik
- Metrik: MAE, RMSE, R² + CI *bootstrap*; validasi silang 5×3; 30 seed
- Tanpa kebocoran: `Performance_Level`, `score_capped` bukan fitur; standardisasi di dalam *pipeline*

## Hasil 1 — linear mengalahkan Random Forest

{md_table(tbl, [3,1,1,1])}
- Selisih RMSE berpasangan (RF − linear): **+{f(pair.delta_RMSE_RF_minus_LR,2)}** {rng(pair.ci_lo, pair.ci_hi,2)}
- Hubungan fitur–skor hampir **linear dan aditif**

## Hasil 2 — dua populasi dalam satu target

![](figures/fig14_residual_diagnostik.png){{height=62%}}

- **{S.n_an} siswa ({pc(S.anr.persen,2)})** skornya +{f(S.anr.residual_min,0)} s.d. +{f(S.anr.residual_maks,0)} poin di atas prediksi; tidak dapat diprediksi dari fitur (AUC {f(S.auc['AUC_Random Forest'],2)})
- {pc(dec.loc[S.LR,'persen_SSE_dari_anomali'],0)} galat kuadrat *test* berasal dari mereka → R² {f(mv.loc[S.LR,'R2'],2)} (val) vs {f(LRm.R2,2)} (test)

## Hasil 3 — faktor dominan

![](figures/fig16_importance_fitur.png){{height=58%}}

- `Attendance` (+{f(imp.iloc[0].beta_std,2)}/SD) dan `Hours_Studied` (+{f(imp.iloc[1].beta_std,2)}/SD) mendominasi
- Individual R² {f(dm.loc['Individual/akademik','ablasi_LR_R2'],2)} ≫ keluarga {f(dm.loc['Keluarga/sosial-ekonomi','ablasi_LR_R2'],2)} ≫ sekolah {f(dm.loc['Sekolah/lingkungan','ablasi_LR_R2'],3)} — **asosiasi, bukan sebab-akibat**

## Klasifikasi dan pengelompokan

- Klasifikasi tiga tingkat: logistik akurasi **{f(cls.loc['Regresi logistik (baseline)','Akurasi'],2)}**, RF {f(cls.loc['Random Forest','Akurasi'],2)}; kesalahan dua tingkat ≈ 0
- K-Means: *silhouette* {f(kc.silhouette,3)} ≈ data teracak ({f(kc.silhouette_null,3)}) → **tidak ada klaster alami**
- Segmen 2×2 (kehadiran × jam belajar) menjelaskan η² = {f(kc.eta2_segmen2x2_test,2)}, jauh lebih berguna

## Risiko: privasi, bias, fairness

![](figures/fig20_fairness.png){{height=52%}}

- Membuang `Learning_Disabilities` + `Family_Income`: selisih TPR **{f(S.fg(S.LOGI,'Learning_Disabilities','gap_TPR_Rendah'),2)} → {f(S.fg(S.LOGI3,'Learning_Disabilities','gap_TPR_Rendah'),2)}**
- RF memprediksi skor siswa rentan terlalu tinggi; linear tanpa bias signifikan
- 8 atribut demografis → {int(priv.iloc[2].n_baris_unik_k1)} siswa unik (k = 1)

## Pembahasan dan keterbatasan

- Hasil sejalan arah literatur (kehadiran, SES) tetapi **lebih ekstrem** (kehadiran r = 0,58 vs ρ = 0,44; `Previous_Scores` lemah) → konsisten dengan data sintetis
- Laporkan MAE + CI + banyak seed; uraikan galat sebelum menilai model
- Keterbatasan: data sintetis, tanpa desain kausal, definisi anomali memakai target, satu dataset

## Kesimpulan

1. Faktor terkuat: **kehadiran dan jam belajar**
2. Individual ≫ sosial-ekonomi pada data ini
3. **Regresi linear** paling sesuai (MAE {f(LRm.MAE,2)}); R² tidak stabil karena {S.n_an} anomali
4. Tidak ada klaster alami
5. Gunakan hanya sebagai **pendukung keputusan manusia**; audit per kelompok

## Demo repositori

`{REPO.replace('https://','')}`

```
data/raw → src/01..14 → tables, figures → article, presentation
bash run_all.sh   # seluruh pipeline dari data mentah
python src/17_check_repro.py A B   # uji reproduksibilitas
```

- Rilis `tugas-1` · `tugas-2` · `tugas-3` · `final` — {tot // 60 + 1} menit, seed 42, {ntab}/{ntab_all} tabel identik pada jalan ulang
"""
(PRES / "presentasi.md").write_text(sl, encoding="utf-8")
env = dict(os.environ, TEXINPUTS=str(ROOT / "docs" / "templates") + ":" + os.environ.get("TEXINPUTS", ""))
cmd = ["pandoc", str(PRES / "presentasi.md"), "-t", "beamer", "-o", str(PRES / "Presentasi_Kelompok06.pdf"), "--pdf-engine=xelatex", "--resource-path", str(ROOT),
       "-V", "theme=Madrid", "-V", "colortheme=default", "-V", "aspectratio=169", "-V", "mainfont=DejaVu Sans", "-V", "monofont=DejaVu Sans Mono", "-V", "fontsize=11pt", "--slide-level=2",
       "--from", "markdown+pipe_tables"]
r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env)
if r.returncode: raise RuntimeError(r.stderr[-1500:])
print("selesai: README, refleksi, laporan reproduksibilitas, presentasi")
