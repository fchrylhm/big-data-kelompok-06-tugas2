"""Menyusun laporan PDF Tugas 2 dari tabel/figur hasil pipeline."""
import json
from pathlib import Path

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle)

from config import FIG, ROOT, TAB

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DV-B", FD + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DV-I", FD + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DV-BI", FD + "DejaVuSans-BoldOblique.ttf"))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

NAMA, NIM, KEL = "Muhamad Fahri Ilham", "2410631250016", "06"
OUT = ROOT / "docs" / "milestones" / "tugas-2" / f"Tugas2_{NIM}_{NAMA.replace(' ', '_')}_Kelompok{KEL}.pdf"
URL_TAG = "https://github.com/fchrylhm/big-data-kelompok-06-tugas2/releases/tag/tugas-2"

body = ParagraphStyle("body", fontName="DV", fontSize=9, leading=13.2, alignment=TA_JUSTIFY, spaceAfter=5)
small = ParagraphStyle("small", parent=body, fontSize=7.6, leading=10, alignment=0, spaceAfter=0)
cap = ParagraphStyle("cap", parent=body, fontSize=8, leading=10.5, alignment=0, textColor=colors.HexColor("#444"), spaceAfter=8)
h1 = ParagraphStyle("h1", fontName="DV-B", fontSize=13, leading=17, spaceBefore=12, spaceAfter=6, textColor=colors.HexColor("#1b3a5c"))
h2 = ParagraphStyle("h2", fontName="DV-B", fontSize=10.3, leading=14, spaceBefore=8, spaceAfter=4, textColor=colors.HexColor("#1b3a5c"))
title = ParagraphStyle("title", fontName="DV-B", fontSize=16, leading=21, alignment=1, spaceAfter=4)
sub = ParagraphStyle("sub", fontName="DV", fontSize=10, leading=14, alignment=1, spaceAfter=3)
bul = ParagraphStyle("bul", parent=body, leftIndent=12, bulletIndent=2, spaceAfter=2.5, alignment=0)

S = []
P = lambda t, st=body: S.append(Paragraph(t, st))
H1 = lambda t: S.append(Paragraph(t, h1))
H2 = lambda t: S.append(Paragraph(t, h2))
def B(items):
    for t in items:
        S.append(Paragraph(t, bul, bulletText="•"))
    S.append(Spacer(1, 3))


def tbl(rows, widths, header=True, fs=7.6, align_right_from=None):
    st = ParagraphStyle("c", parent=small, fontSize=fs, leading=fs + 2.4)
    stb = ParagraphStyle("cb", parent=st, fontName="DV-B", textColor=colors.white)
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(str(c), stb if (header and i == 0) else st) for c in r])
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1 if header else 0)
    sty = [("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#b8c4d0")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if header:
        sty.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1b3a5c")))
        for i in range(1, len(rows)):
            if i % 2 == 0:
                sty.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#eef3f8")))
    t.setStyle(TableStyle(sty))
    S.append(t); S.append(Spacer(1, 4))


def df_tbl(df, widths, fs=7.6):
    tbl([list(df.columns)] + df.astype(str).values.tolist(), widths, fs=fs)


def fig(name, width_cm, caption):
    from PIL import Image as PI
    w, h = PI.open(FIG / name).size
    S.append(KeepTogether([Image(str(FIG / name), width=width_cm * cm, height=width_cm * cm * h / w),
                           Paragraph(caption, cap)]))


def f(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


# ---------- data ----------
prof = json.loads((TAB / "profil_ringkasan.json").read_text())
acq = json.loads((ROOT / "data" / "raw" / "acquisition_log.json").read_text())
dd = pd.read_csv(ROOT / "docs" / "data_dictionary.csv")
miss = pd.read_csv(TAB / "profil_missing.csv")
outl = pd.read_csv(TAB / "profil_outlier.csv")
dist = pd.read_csv(TAB / "profil_distribusi.csv")
clog = pd.read_csv(TAB / "cleaning_log.csv")
cor = pd.read_csv(TAB / "eda_korelasi_target.csv")
eta = pd.read_csv(TAB / "eda_kategorikal_eta.csv")
dim = pd.read_csv(TAB / "eda_dimensi_r2.csv")
desc = pd.read_csv(TAB / "eda_deskriptif_numerik.csv", index_col=0)
seg = pd.read_csv(TAB / "eda_segmen_belajar_hadir.csv")
beta = pd.read_csv(TAB / "eda_koefisien_terstandar.csv")

# ================= HALAMAN JUDUL =================
S.append(Paragraph("LAPORAN KUALITAS DATA DAN EXPLORATORY DATA ANALYSIS", title))
S.append(Paragraph("Tugas 2: Akuisisi, Kualitas Data, dan Exploratory Data Analysis", sub))
S.append(Paragraph("<i>Analisis Faktor-Faktor yang Memengaruhi Performa Akademik Siswa Menggunakan Pendekatan Regresi dan Klasifikasi pada Dataset Student Performance Factors</i>", sub))
S.append(Spacer(1, 8))
tbl([["Nama", NAMA], ["NIM", NIM], ["Kelompok", "06"],
     ["Daftar anggota", "Muhamad Fahri Ilham (2410631250016); Ayyubi Wibowo Sentosa (2410631250043)"],
     ["Mata kuliah", "Pengantar Big Data, Program Studi Sistem Informasi, Fakultas Ilmu Komputer, Universitas Singaperbangsa Karawang"],
     ["URL release/tag tugas-2", URL_TAG]], [4, 12.6], header=False, fs=8.4)

H2("Kontribusi pribadi")
B(["Menyusun skrip akuisisi dan verifikasi checksum, serta menata struktur repositori (<i>data/raw</i>, <i>data/processed</i>, <i>src</i>, <i>figures</i>, <i>tables</i>, <i>docs</i>).",
   "Menyusun kamus data dan catatan cleaning, termasuk keputusan penanganan nilai kosong, outlier, dan skor di atas 100.",
   "Menjalankan profiling kualitas data serta EDA untuk pertanyaan analitik 1 sampai 4, lalu merevisi dokumen Tugas 1.",
   "Bersama Ayyubi Wibowo Sentosa meninjau hasil profiling dan menyepakati aturan cleaning sebelum repositori diberi tag <i>tugas-2</i>."])

H1("Ringkasan Eksekutif")
P(f"Dataset <i>Student Performance Factors</i> terdiri atas {prof['n_rows']:,} baris dan {prof['n_cols']} kolom (19 prediktor dan satu target, <i>Exam_Score</i>). "
  "Berkas diperiksa dengan checksum SHA-256 dan disimpan tanpa perubahan pada <i>data/raw/</i>. Hasil profiling menunjukkan kualitas data yang secara umum baik: tidak ada baris duplikat, "
  "tidak ada inkonsistensi penulisan kategori, dan skema sesuai dengan Data Card. Masalah yang ditemukan hanya tiga: (1) 229 baris (3,47%) memiliki nilai kosong pada tiga kolom kategorikal, "
  "(2) satu baris memiliki <i>Exam_Score</i> = 101, melampaui batas skala 100, dan (3) outlier statistik pada <i>Hours_Studied</i>, <i>Tutoring_Sessions</i>, dan <i>Exam_Score</i> yang secara substantif masih masuk akal.")
P("Temuan EDA utama: <b>Attendance</b> (&rho; = 0,67) dan <b>Hours_Studied</b> (&rho; = 0,48) adalah dua variabel dengan hubungan terkuat terhadap <i>Exam_Score</i>. "
  "Dimensi individual/akademik menjelaskan sekitar 62,5% varians (R&sup2; validasi silang), jauh di atas dimensi keluarga (7,7%) dan sekolah (2,3%). "
  "Seluruh prediktor nyaris tidak saling berkorelasi (|&rho;| &le; 0,03), pola yang lazim pada data sintetis. Hal ini perlu dicantumkan sebagai keterbatasan generalisasi.")

# ================= 1 AKUISISI =================
H1("1. Akuisisi Data")
tbl([["Atribut", "Nilai"],
     ["Dataset / penerbit", "Student Performance Factors / Kaggle, pengguna lainguyn123"],
     ["URL", acq["url"]],
     ["Lisensi", acq["license"]],
     ["Tanggal akses pertama", "6 September 2026 (Tugas 1)"],
     ["Tanggal verifikasi ulang", "16 November 2026 (checksum dihitung ulang oleh <i>src/01_acquire.py</i>)"],
     ["Metode / parameter", "Unduhan manual dari halaman dataset; skrip menyediakan alternatif <i>kagglehub.dataset_download('" + acq["parameter"]["slug"] + "')</i>. Berkas <i>StudentPerformanceFactors.csv</i>, pemisah koma, akhir baris CRLF, UTF-8"],
     ["Versi", "Nomor versi Kaggle tidak tersimpan di dalam CSV; dicatat sebagai satu <i>snapshot</i> yang diidentifikasi oleh checksum"],
     ["Ukuran", f"{acq['ukuran_byte']:,} byte (&asymp; 627 KB); {acq['jumlah_baris']:,} baris x {acq['jumlah_kolom']} kolom".replace(",", ".")],
     ["SHA-256", f"<font size=6.6>{acq['sha256']}</font>"],
     ["Verifikasi checksum", "Sesuai dengan nilai acuan pada <i>src/config.py</i>"]], [4, 12.6])
P("Data mentah disimpan pada <i>data/raw/StudentPerformanceFactors.csv</i> dan tidak pernah disunting manual. Seluruh perubahan dikerjakan oleh skrip di <i>src/</i> dan dapat dijalankan ulang. "
  "Metadata akuisisi tersimpan dalam <i>data/raw/acquisition_log.json</i>. Bila checksum berkas hasil unduhan di kemudian hari berbeda dari acuan, skrip akan memberi peringatan sebagai tanda bahwa penerbit memperbarui data.")

# ================= 2 KAMUS =================
H1("2. Kamus Data")
P("<b>Grain</b>: satu baris merepresentasikan satu siswa pada satu waktu (<i>cross-sectional</i>). <b>Kunci</b>: dataset tidak memiliki kunci alami atau ID siswa, sehingga pada data terolah ditambahkan kunci pengganti <i>student_id</i> (S0001 sampai S6607) berdasarkan urutan baris mentah. "
  "<b>Target</b>: <i>Exam_Score</i>. Versi lengkap tersedia pada <i>docs/data_dictionary.csv</i> dan <i>.md</i>.")
d2 = dd[["variabel", "tipe_statistik", "satuan", "rentang_atau_kategori", "peran", "n_missing", "deskripsi"]].copy()
d2.columns = ["Variabel", "Tipe", "Satuan", "Rentang / kategori", "Peran", "Missing", "Deskripsi"]
df_tbl(d2, [3.7, 2.1, 1.7, 3.4, 1.5, 1.1, 3.1], fs=6.8)
P("Kolom tambahan pada data terolah: <i>student_id</i>; penanda <i>score_capped</i>, <i>Teacher_Quality_was_missing</i>, <i>Parental_Education_Level_was_missing</i>, <i>Distance_from_Home_was_missing</i>, <i>Hours_Studied_outlier</i>, <i>Tutoring_Sessions_outlier</i>; dan label turunan <i>Performance_Level</i> (Rendah, Sedang, Tinggi).", small)
S.append(Spacer(1, 4))

# ================= 3 PROFILING =================
H1("3. Profiling Kualitas Data")
H2("3.1 Skema dan perubahan skema")
P("Seluruh 20 kolom ada, tidak ada kolom tak terduga, dan tipe data sesuai dengan kontrak skema pada <i>src/config.py</i> (enam prediktor numerik dan target bertipe integer; 13 prediktor bertipe teks). "
  "Karena hanya satu <i>snapshot</i> yang diperoleh, perubahan skema antarversi tidak dapat dibandingkan. Sebagai gantinya, <i>02_profile.py</i> memvalidasi skema setiap kali dijalankan sehingga perubahan nama, jumlah, atau tipe kolom pada pengunduhan berikutnya langsung terdeteksi.")
H2("3.2 Nilai kosong (null)")
m2 = miss.copy()
m2.columns = ["Kolom", "n null", "% null", "Rata-rata skor (null)", "Rata-rata skor (terisi)", "p Mann-Whitney"]
df_tbl(m2.assign(**{"% null": m2["% null"].map(lambda v: f(v)), "Rata-rata skor (null)": m2["Rata-rata skor (null)"].map(f),
                    "Rata-rata skor (terisi)": m2["Rata-rata skor (terisi)"].map(f), "p Mann-Whitney": m2["p Mann-Whitney"].map(lambda v: f(v, 3))}),
       [4.2, 1.6, 1.6, 3.4, 3.4, 2.4])
P(f"Nilai kosong hanya muncul pada tiga kolom kategorikal. Sebanyak {prof['baris_dengan_null']} baris (3,47%) terdampak: 223 baris dengan satu kolom kosong dan 6 baris dengan dua kolom kosong. "
  "Rata-rata skor kelompok kosong tidak berbeda nyata dari kelompok terisi (p &gt; 0,05 pada ketiga kolom) dan antarkolom tidak saling berkorelasi, sehingga pola kosong konsisten dengan <i>missing completely at random</i> (MCAR). Kesimpulan ini bersifat indikatif karena mekanisme sebenarnya tidak dapat dibuktikan dari data.")
H2("3.3 Duplikasi")
P("Tidak ditemukan baris duplikat penuh (0 baris) maupun duplikat berdasarkan seluruh fitur tanpa target (0 baris). Tidak ada ID siswa yang dapat diperiksa keunikannya.")
H2("3.4 Outlier dan validitas rentang")
o2 = outl[["kolom", "batas_bawah_iqr", "batas_atas_iqr", "n_outlier_bawah", "n_outlier_atas", "n_|z|>3", "min", "max", "n_di_luar_rentang_logis"]].copy()
o2.columns = ["Kolom", "Batas bawah IQR", "Batas atas IQR", "n di bawah", "n di atas", "n |z|>3", "Min", "Maks", "n di luar rentang logis"]
df_tbl(o2.assign(**{"Batas bawah IQR": o2["Batas bawah IQR"].map(lambda v: f(v, 1)), "Batas atas IQR": o2["Batas atas IQR"].map(lambda v: f(v, 1))}),
       [3.1, 1.8, 1.8, 1.4, 1.4, 1.4, 1.1, 1.2, 2.4], fs=7)
B(["<b>Hours_Studied</b>: 43 nilai di luar batas IQR (4 sampai 36 jam/minggu), maksimum 44 jam. Nilai ini plausibel sehingga dipertahankan dan ditandai.",
   "<b>Tutoring_Sessions</b>: 430 nilai di atas 3,5 sesi/bulan (maksimum 8). Distribusi condong ke kanan (skewness 0,82); nilai tinggi sah secara substantif sehingga dipertahankan dan ditandai.",
   "<b>Exam_Score</b>: 104 titik di luar batas IQR (59 sampai 75) merupakan ekor distribusi yang memang panjang. Hanya <b>satu</b> nilai yang tidak valid secara skala, yaitu 101 pada baris S1526 (siswa dengan Hours_Studied 27 dan Attendance 98), karena skor ujian tidak dapat melebihi 100.",
   "Kolom lain (Attendance, Sleep_Hours, Previous_Scores, Physical_Activity) tidak memiliki outlier dan seluruh nilainya berada dalam rentang logis."])
H2("3.5 Distribusi")
ds = dist.copy(); ds.columns = ["Kolom", "Skewness", "Kurtosis ekses", "p uji normalitas", "D (KS vs seragam)"]
ds["Skewness"] = ds["Skewness"].map(f); ds["Kurtosis ekses"] = ds["Kurtosis ekses"].map(f); ds["D (KS vs seragam)"] = ds["D (KS vs seragam)"].map(lambda v: f(v, 3))
ds["p uji normalitas"] = ds["p uji normalitas"].map(lambda v: "&lt; 0,001" if v < 0.001 else f(v, 3))
df_tbl(ds, [3.6, 2.2, 2.6, 3.4, 3.4])
fig("fig02_distribusi_numerik.png", 14.5, "Gambar 1. Distribusi enam variabel numerik. Attendance dan Previous_Scores mendekati seragam, Hours_Studied dan Physical_Activity mendekati normal, Tutoring_Sessions condong ke kanan.")
P("<i>Attendance</i> (60 sampai 100) dan <i>Previous_Scores</i> (50 sampai 100) berbentuk hampir seragam (D = 0,02), sedangkan <i>Hours_Studied</i> dan <i>Physical_Activity</i> tidak menyimpang dari normal. "
  "<i>Exam_Score</i> berekor kanan panjang (skewness 1,64; kurtosis ekses 10,6) karena sebagian kecil siswa bernilai sangat tinggi, termasuk nilai 101 tadi. Bentuk distribusi seperti ini, ditambah korelasi antarprediktor yang hampir nol (lihat bagian 5), menguatkan dugaan bahwa data dibangkitkan secara sintetis.")
fig("fig10_missing.png", 9, "Gambar 2. Jumlah nilai kosong per kolom pada data mentah.")
H2("3.6 Inkonsistensi kategori")
P("Seluruh 13 kolom kategorikal diperiksa untuk spasi di tepi, perbedaan kapitalisasi, dan level di luar daftar Data Card. Hasilnya tidak ada inkonsistensi: kategori ordinal hanya berisi Low/Medium/High (atau padanannya), biner hanya berisi dua nilai, dan <i>Peer_Influence</i> hanya Positive/Neutral/Negative.")
H2("3.7 Label (target)")
P(f"<i>Exam_Score</i> bertipe integer tanpa nilai kosong, rata-rata {f(desc.loc['Exam_Score','mean'])}, median 67, simpangan baku {f(desc.loc['Exam_Score','std'])}, dan rentang teramati 55 sampai 101. "
  "Sekitar 98% skor berada pada rentang 60 sampai 75, sehingga variasi target sempit. Dampaknya, perbedaan antarkelompok yang tampak kecil dalam poin tetap bisa bermakna. Satu skor 101 dinilai sebagai galat entri. "
  "Untuk keperluan klasifikasi dibuat <i>Performance_Level</i> berdasarkan tertil (Rendah &le; 66; Sedang 67 sampai 69; Tinggi &ge; 70) dengan proporsi 43,6%, 31,8%, dan 24,6%, jadi kelasnya cukup seimbang.")
fig("fig01_distribusi_target.png", 14, "Gambar 3. Distribusi Exam_Score.")

# ================= 4 CLEANING =================
H1("4. Cleaning, Integrasi, dan Transformasi")
P("Seluruh langkah dilakukan oleh <i>src/03_clean.py</i> dan dicatat otomatis dalam <i>tables/cleaning_log.csv</i>. Keluaran: <i>data/processed/student_performance_clean.csv</i> (label asli, 6.607 baris x 28 kolom) dan <i>student_performance_model_ready.csv</i> (terkodekan, 6.607 x 29 kolom).")
c2 = clog.copy(); c2.columns = ["Langkah", "Aksi", "Baris terdampak", "Alasan"]
df_tbl(c2, [3.0, 5.6, 1.5, 6.5], fs=6.8)
P("<b>Alasan keputusan penting.</b> (a) Nilai kosong diimputasi dengan modus, bukan baris dibuang, karena kosong hanya 1,0 sampai 1,4% per kolom dan tampak acak; membuang 229 baris akan mengurangi data tanpa manfaat jelas. Kolom penanda <i>_was_missing</i> memungkinkan analisis sensitivitas pada tahap pemodelan. "
  "(b) Skor 101 dibatasi menjadi 100 dan ditandai, bukan baris dihapus, supaya jumlah baris tetap 6.607. (c) Outlier tidak dibuang karena tidak ada indikasi galat. "
  "(d) Pengodean ordinal mengikuti urutan alami kategori, <i>Peer_Influence</i> di-<i>one-hot</i> dengan Negative sebagai acuan. Normalisasi skala sengaja tidak dilakukan pada berkas ini untuk menghindari kebocoran data; skala akan disesuaikan di dalam <i>pipeline</i> setelah pembagian data latih dan uji.")
P("<b>Integrasi.</b> Dataset bersumber dari satu berkas sehingga tidak ada penggabungan antartabel. Tahap integrasi terbatas pada pemetaan metadata kamus data ke kolom, dan hal ini dicatat secara eksplisit sebagai langkah I1 agar transparan.")

# ================= 5 EDA =================
H1("5. Exploratory Data Analysis")
H2("5.1 Statistik deskriptif")
dsc = desc.reset_index().rename(columns={"index": "Variabel"})
dsc = dsc[["Variabel", "mean", "std", "min", "25%", "50%", "75%", "max", "skew"]]
dsc.columns = ["Variabel", "Rata-rata", "SD", "Min", "Q1", "Median", "Q3", "Maks", "Skew"]
for c in dsc.columns[1:]:
    dsc[c] = dsc[c].map(lambda v: f(v))
df_tbl(dsc, [3.6, 1.8, 1.4, 1.4, 1.4, 1.6, 1.4, 1.5, 1.5])
P("Distribusi kategorikal cukup beragam. Sebagian besar siswa bersekolah negeri (69,6%), tidak berkesulitan belajar (89,5%), dan memiliki akses internet (92,4%). Level <i>Medium</i> mendominasi sebagian besar variabel ordinal (sekitar 50 sampai 59%), kecuali <i>Family_Income</i> yang terbagi hampir sama antara Low dan Medium (sekitar 40% masing-masing). Tabel frekuensi lengkap ada pada <i>tables/eda_frekuensi_kategorikal.csv</i>.")

H2("5.2 Pertanyaan 1: faktor dengan korelasi terkuat terhadap skor ujian")
c3 = cor[["variabel", "jenis", "pearson_r", "spearman_rho"]].copy()
c3.columns = ["Variabel", "Jenis", "Pearson r", "Spearman &rho;"]
c3["Pearson r"] = c3["Pearson r"].map(lambda v: f(v, 3)); c3["Spearman &rho;"] = c3["Spearman &rho;"].map(lambda v: f(v, 3))
df_tbl(c3, [5, 2.5, 3, 3.2])
fig("fig04_korelasi_target.png", 11, "Gambar 4. Korelasi Spearman variabel numerik dan ordinal terhadap Exam_Score.")
fig("fig05_scatter_belajar_hadir.png", 14.5, "Gambar 5. Hubungan Hours_Studied dan Attendance dengan Exam_Score; garis regresi linear berwarna merah.")
P("<b>Attendance</b> adalah faktor terkuat (r = 0,58; &rho; = 0,67), diikuti <b>Hours_Studied</b> (r = 0,45; &rho; = 0,48). Hubungan keduanya mendekati linear dan positif. Faktor berikutnya jauh lebih lemah dan berada pada kisaran 0,15 sampai 0,19: "
  "<i>Previous_Scores</i>, <i>Access_to_Resources</i>, <i>Parental_Involvement</i>, dan <i>Tutoring_Sessions</i>. <i>Sleep_Hours</i> dan <i>Physical_Activity</i> hampir tidak berhubungan (|r| &lt; 0,03). "
  "Temuan bahwa <i>Previous_Scores</i> hanya berkorelasi 0,175 patut dicatat karena capaian sebelumnya umumnya menjadi prediktor yang kuat pada data pendidikan nyata. Ini menjadi indikasi lain bahwa data tidak sepenuhnya mencerminkan perilaku populasi siswa sungguhan.")
fig("fig03_heatmap_korelasi.png", 12.5, "Gambar 6. Matriks korelasi Spearman. Antarprediktor korelasinya mendekati nol (maksimum |&rho;| = 0,03), sehingga multikolinearitas bukan masalah.")

H2("5.3 Pertanyaan 2: faktor sosial-ekonomi dibandingkan faktor individual")
e2 = eta[["variabel", "eta_kuadrat", "p_kruskal"]].copy()
e2["eta_kuadrat"] = (e2["eta_kuadrat"] * 100).map(lambda v: f(v, 2) + "%")
e2["p_kruskal"] = e2["p_kruskal"].map(lambda v: "&lt; 0,001" if v < 0.001 else f(v, 3))
e2.columns = ["Variabel kategorikal", "Eta kuadrat", "p Kruskal-Wallis"]
df_tbl(e2, [6, 3, 4])
fig("fig06_boxplot_kategorikal.png", 14.5, "Gambar 7. Distribusi Exam_Score menurut enam variabel kategorikal (outlier disembunyikan).")
d3 = dim.copy(); d3.columns = ["Dimensi", "Jumlah variabel", "R&sup2; CV (rata-rata)", "SD antarlipatan"]
for c in d3.columns[2:]:
    d3[c] = d3[c].map(lambda v: f(v, 3))
df_tbl(d3, [5.2, 3, 3.6, 3.2])
fig("fig08_dimensi_r2.png", 9.5, "Gambar 8. Daya jelaskan masing-masing dimensi (regresi linear, validasi silang 5-fold). Simpangan baku antarlipatan tinggi pada dimensi individual karena ekor panjang target.")
P("Faktor individual/akademik jauh lebih dominan. R&sup2; validasi silang dimensi ini adalah 0,625, dibandingkan 0,077 untuk keluarga/sosial-ekonomi dan 0,023 untuk sekolah/lingkungan. Hampir seluruh daya jelas dimensi individual berasal dari tiga variabel (<i>Hours_Studied</i>, <i>Attendance</i>, <i>Previous_Scores</i>) yang bersama-sama sudah mencapai R&sup2; = 0,58. "
  "Di dalam dimensi keluarga, <i>Access_to_Resources</i> (&eta;&sup2; = 2,9%) dan <i>Parental_Involvement</i> (2,5%) memiliki efek terbesar; <i>Family_Income</i> hanya 0,9% dan <i>Parental_Education_Level</i> 1,1%. "
  "Selisih rata-rata skor antara kategori terendah dan tertinggi kecil dalam poin (misalnya akses sumber daya Low 66,2 vs High 68,1; keterlibatan orang tua 66,4 vs 68,1), namun konsisten dan signifikan secara statistik. "
  "<i>School_Type</i> dan <i>Gender</i> tidak menunjukkan perbedaan (p = 0,35 dan 0,55). Seluruh angka ini menggambarkan asosiasi, bukan hubungan sebab-akibat.")

H2("5.4 Pertanyaan 3: indikasi awal kemampuan prediksi")
P("EDA ini tidak membangun model final, tetapi regresi linear berganda sebagai pemeriksaan kewajaran memberikan R&sup2; validasi silang sekitar 0,74 pada seluruh 19 prediktor. Angka ini menjadi titik acuan awal bagi tahap pemodelan; metrik RMSE, MAE, dan R&sup2; pada data uji tetap akan dilaporkan pada tahap berikutnya. "
  "Koefisien terstandar terbesar dimiliki <i>Attendance</i> (+2,30 poin per 1 SD) dan <i>Hours_Studied</i> (+1,77), lalu <i>Access_to_Resources</i> (+0,72), <i>Previous_Scores</i> (+0,70), dan <i>Parental_Involvement</i> (+0,69).")
fig("fig07_eta_kategorikal.png", 10.5, "Gambar 9. Ukuran efek (eta kuadrat) variabel kategorikal terhadap Exam_Score.")

H2("5.5 Pertanyaan 4: indikasi pengelompokan siswa")
s2 = seg.copy(); s2.columns = ["Jam belajar", "Kehadiran", "n", "Rata-rata skor", "SD"]
s2["Rata-rata skor"] = s2["Rata-rata skor"].map(f); s2["SD"] = s2["SD"].map(f)
df_tbl(s2, [4, 4, 2, 3, 2])
fig("fig09_segmen.png", 7, "Gambar 10. Rata-rata Exam_Score pada empat segmen (pemisahan di median Hours_Studied dan Attendance).")
P("Pembagian sederhana berdasarkan median jam belajar dan kehadiran menghasilkan empat segmen dengan selisih jelas: siswa yang rendah pada keduanya rata-rata 63,8, sedangkan yang tinggi pada keduanya 70,4, sehingga selisihnya 6,6 poin. "
  "Pengaruh kehadiran (&asymp; 3,9 poin) sedikit lebih besar daripada jam belajar (&asymp; 2,8 poin) dan efeknya bersifat aditif. Ini adalah indikasi awal saja; pengelompokan formal dengan K-Means dan penentuan jumlah klaster dilakukan pada tahap analisis lanjutan sesuai rencana Tugas 1.")

# ================= 6 DRAF ARTIKEL =================
S.append(PageBreak())
H1("6. Draf Bagian Data dan Persiapan Data (untuk Artikel)")
H2("6.1 Data")
P("Penelitian ini menggunakan dataset publik <i>Student Performance Factors</i> yang diunggah pengguna lainguyn123 pada platform Kaggle dan dirilis dengan lisensi CC0 1.0 Universal. Berkas diakses pada 6 September 2026 dan diverifikasi ulang pada 16 November 2026 menggunakan checksum SHA-256. "
  "Dataset berisi 6.607 catatan siswa dengan 20 atribut yang merekam kondisi pada satu waktu tertentu (<i>cross-sectional</i>); setiap baris mewakili satu siswa. Sembilan belas atribut berperan sebagai prediktor yang mencakup dimensi individual (jam belajar, kehadiran, skor sebelumnya, motivasi, tidur, aktivitas fisik, bimbingan belajar, kegiatan ekstrakurikuler, kesulitan belajar, jenis kelamin), "
  "keluarga (keterlibatan dan pendidikan orang tua, pendapatan, akses sumber belajar dan internet), serta sekolah dan lingkungan (kualitas guru, jenis sekolah, jarak ke sekolah, pengaruh teman sebaya). Variabel target adalah skor ujian akhir (<i>Exam_Score</i>).")
P("Penerbit tidak menjelaskan metode pengumpulan, periode, maupun wilayah asal data. Analisis statistik menunjukkan korelasi yang hampir nol antarprediktor serta bentuk sebaran yang mendekati seragam atau normal pada beberapa variabel, yang mengarah pada kemungkinan bahwa data dibangkitkan secara sintetis. "
  "Oleh karena itu, temuan penelitian ini dibaca sebagai gambaran hubungan pada dataset tersebut dan bukan sebagai generalisasi terhadap populasi siswa tertentu, termasuk di Indonesia.")
H2("6.2 Persiapan Data")
P("Persiapan data dilakukan lewat skrip yang dapat dijalankan ulang dan mempertahankan berkas mentah tanpa perubahan. Pemeriksaan kualitas mencakup nilai kosong, duplikasi, outlier, distribusi, konsistensi kategori, validitas label, dan kesesuaian skema. "
  "Tidak ditemukan baris duplikat maupun inkonsistensi penulisan kategori. Nilai kosong terdapat pada tiga atribut kategorikal (<i>Teacher_Quality</i>, <i>Parental_Education_Level</i>, <i>Distance_from_Home</i>) dengan total 229 baris (3,47%). "
  "Karena rata-rata skor ujian kelompok kosong tidak berbeda nyata dari kelompok terisi, nilai kosong diasumsikan mendekati acak dan diimputasi dengan modus, disertai kolom penanda untuk analisis sensitivitas.")
P("Satu skor ujian bernilai 101, melebihi batas skala 100, sehingga dikoreksi menjadi 100 dan ditandai. Outlier statistik pada jam belajar, sesi bimbingan, dan skor ujian dipertahankan karena nilainya masuk akal secara substantif. "
  "Variabel ordinal dikodekan menurut urutan alaminya, variabel biner dikodekan 0/1, dan pengaruh teman sebaya dikodekan <i>one-hot</i>. Untuk pendekatan klasifikasi dibentuk kategori kinerja (Rendah, Sedang, Tinggi) berdasarkan tertil skor ujian. "
  "Standardisasi variabel numerik ditunda hingga setelah pembagian data latih dan uji agar tidak terjadi kebocoran informasi.")

# ================= 7 REVISI TUGAS 1 =================
H1("7. Revisi Hasil Tugas 1")
P("Pengerjaan Tugas 2 mengungkap beberapa hal pada dokumen Tugas 1 yang perlu diperbaiki. Berikut daftar revisi dan statusnya.")
tbl([["No", "Bagian Tugas 1", "Temuan", "Revisi"],
     ["1", "Proposal bab 2 dan Data Card bagian 1 (ukuran)", "Ukuran berkas tertulis sekitar 60 KB, padahal berkas aktual berukuran 641.949 byte (&asymp; 627 KB).", "Diperbaiki menjadi &asymp; 627 KB (0,63 MB)."],
     ["2", "URL Kaggle", "Penulisan URL berbeda antardokumen (proposal vs Data Card).", "Disamakan menjadi https://www.kaggle.com/datasets/lainguyn123/student-performance-factors. Mohon dicocokkan sekali lagi dengan halaman Kaggle sebelum dikumpulkan."],
     ["3", "Data Card bagian 3 (kamus atribut)", "Belum memuat satuan, rentang nilai, dan jumlah missing; target ditulis hanya sebagai numerik.", "Diganti dengan kamus data lengkap (bagian 2 laporan ini); target dicatat sebagai integer 55 sampai 101 (dibatasi 100)."],
     ["4", "Data Card bagian 4 (kualitas)", "Missing value dan duplikasi masih berupa rencana pemeriksaan.", "Diperbarui dengan hasil: 229 baris (3,47%) memiliki nilai kosong, 0 duplikat, 1 skor melebihi 100."],
     ["5", "Proposal 3.2 (potensi bias)", "Metode pengumpulan data disebut tidak diketahui, tanpa bukti arah.", "Ditambahkan indikasi data sintetis (korelasi antarprediktor &asymp; 0; sebaran seragam)."],
     ["6", "Proposal 2 (versi data)", "Disebut tidak ada riwayat versi mayor; tidak dapat diverifikasi dari berkas.", "Dicatat sebagai satu snapshot yang diidentifikasi checksum SHA-256."],
     ["7", "Proposal 5.1 dan 5.3 (metode)", "Penanganan missing dan outlier masih bersifat umum.", "Dikonkretkan: imputasi modus dengan penanda; outlier ditandai dan tidak dibuang; Performance_Level dari tertil untuk klasifikasi."],
     ["8", "Proposal 1.4 (pertanyaan analitik)", "Pertanyaan 1, 2, dan 4 kini memiliki jawaban awal dari EDA; pertanyaan 3 memiliki acuan awal R&sup2; &asymp; 0,74.", "Pertanyaan tetap, status dicatat pada bagian 5 laporan ini."]],
    [0.8, 3.5, 6.2, 6.1], fs=7)

# ================= 8 KETERBATASAN =================
H1("8. Keterbatasan dan Langkah Selanjutnya")
B(["<b>Asal data tidak diketahui</b> dan kemungkinan sintetis, sehingga kesimpulan tidak boleh digeneralisasi.",
   "Korelasi dan ukuran efek adalah <b>asosiasi</b>, bukan sebab-akibat.",
   "Imputasi modus mengasumsikan MCAR; analisis sensitivitas dengan kolom <i>_was_missing</i> disarankan pada tahap model.",
   "Ukuran efek variabel kategorikal kecil, sehingga perbedaan rata-rata yang bermakna statistik belum tentu bermakna praktis.",
   "Tahap berikutnya: pembagian data latih dan uji, regresi linear berganda sebagai baseline, Random Forest dengan analisis <i>feature importance</i>, dan K-Means, dengan standardisasi di dalam <i>pipeline</i>."])

# ================= 9 REPRODUKSI =================
H1("9. Struktur Repositori dan Cara Reproduksi")
P("<font name='DV' size=7.6>data/raw/ (CSV asli + acquisition_log.json) | data/processed/ (clean + model_ready) | src/ (01_acquire, 02_profile, 03_clean, 04_eda, 05_data_dictionary, 06_build_report) | tables/ | figures/ | docs/ (kamus data, catatan cleaning, draf bagian Data, revisi Tugas 1, milestones/tugas-2/)</font>", small)
S.append(Spacer(1, 4))
P("Perintah: <font name='DV' size=8>pip install -r requirements.txt</font>, lalu <font name='DV' size=8>python src/01_acquire.py</font>, <font name='DV' size=8>02_profile.py</font>, <font name='DV' size=8>03_clean.py</font>, <font name='DV' size=8>04_eda.py</font>, <font name='DV' size=8>05_data_dictionary.py</font>. "
  f"Setiap anggota mengumpulkan laporan melalui LMS masing-masing dengan URL release/tag <i>tugas-2</i> yang sama: {URL_TAG}.")


def footer(c, d):
    c.saveState(); c.setFont("DV", 7.5); c.setFillColor(colors.grey)
    c.drawString(2 * cm, 1.2 * cm, f"Tugas 2 Pengantar Big Data  |  {NAMA} ({NIM})  |  Kelompok {KEL}")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Halaman {d.page}"); c.restoreState()


doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm,
                        title="Tugas 2 - Akuisisi, Kualitas Data, dan EDA", author=NAMA)
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("OK ->", OUT)
