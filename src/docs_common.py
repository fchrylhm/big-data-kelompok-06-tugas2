"""Pembantu pembuatan dokumen (Tugas 3 dan 4): semua angka diambil dari tables/*.csv agar konsisten.
Dokumen disusun sebagai Markdown lalu dikonversi ke PDF dengan pandoc + xelatex."""
import json, subprocess
from pathlib import Path
import pandas as pd
from config import MS, ROOT, TAB

NAMA, NIM, KEL = "Ayyubi Wibowo Sentosa", "2410631250043", "06"
REPO = "https://github.com/fchrylhm/big-data-kelompok-06-tugas2"
URL_T3 = REPO + "/releases/tag/tugas-3"; URL_FINAL = REPO + "/releases/tag/final"
read = lambda n, **k: pd.read_csv(TAB / f"{n}.csv", **k)

def f(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")
def pc(x, d=1):  # x dalam persen
    return f(x, d) + "%"
def rng(lo, hi, d=3): return f"[{f(lo, d)}; {f(hi, d)}]"

def md_table(df, widths=None, align=None):
    cols = list(df.columns); w = widths or [1] * len(cols); tot = sum(w)
    sep = "|".join("-" * max(3, int(60 * x / tot)) + (":" if (align and align[i] == "r") else "") for i, x in enumerate(w))
    rows = ["| " + " | ".join(map(str, cols)) + " |", "|" + sep + "|"]
    for r in df.fillna("tanpa batas").astype(str).values.tolist():
        rows.append("| " + " | ".join(c.replace("|", "/") for c in r) + " |")
    return "\n".join(rows) + "\n"

def fig(name, caption, width=92):
    return f"\n![{caption}](figures/{name}){{width={width}%}}\n"

P = json.loads((MS / "params.json").read_text())
mt, mv, cvs, pair = read("t3_metrik_regresi_test").set_index("model"), read("t3_metrik_regresi_validation").set_index("model"), read("t3_cv_stabilitas").set_index("model"), read("t3_selisih_berpasangan").iloc[0]
cls = read("t3_metrik_klasifikasi").set_index("model"); anr = read("t3_error_anomali_ringkasan").iloc[0]; dec = read("t3_error_penguraian").set_index("model").rename(index={"Regresi linear": "Regresi linear (baseline)"})
dg = read("t3_error_diagnostik").set_index("model"); auc = read("t3_error_prediktabilitas_anomali").iloc[0]; aso = read("t3_error_anomali_asosiasi")
seg = read("t3_error_segmen"); imp = read("t3_importance_fitur"); dm = read("t3_ablasi_dimensi").set_index("dimensi"); top3 = read("t3_ablasi_top3").iloc[0]
rk = read("t3_importance_korelasi_peringkat").iloc[0]; sv = read("t3_sensitivitas_varian"); ss = read("t3_sensitivitas_seed_ringkasan", index_col=0)
ssc = read("t3_sensitivitas_seed_korelasi").iloc[0, 0]; kc = read("t3_klaster_ringkasan").iloc[0]; kp = read("t3_klaster_profil", index_col=0)
fgap = read("t3_fairness_gap"); fbias = read("t3_fairness_bias_regresi").replace({"model": {"Regresi linear": "Regresi linear (baseline)"}}); fcls = read("t3_fairness_klasifikasi"); priv = read("t3_privasi_kanonim")
split = read("t3_split_ringkasan").set_index("split"); tune = read("t3_tuning_rf")
LR, HB, RF, DU = "Regresi linear (baseline)", "Regresi robust (Huber)", "Random Forest", "Rata-rata (dummy)"

def pandoc(md_path, pdf_path, title_note=""):
    hdr = ROOT / "docs" / "templates" / "header.tex"
    cmd = ["pandoc", str(md_path), "-o", str(pdf_path), "--pdf-engine=xelatex", "--resource-path", str(ROOT), "-H", str(hdr),
           "-V", "geometry:margin=2.2cm", "-V", "fontsize=10pt", "-V", "mainfont=DejaVu Serif", "-V", "sansfont=DejaVu Sans",
           "-V", "monofont=DejaVu Sans Mono", "-V", "colorlinks=true", "-V", "linkcolor=black", "-V", "urlcolor=blue", "--from", "markdown+pipe_tables+tex_math_dollars"]
    import os; env = dict(os.environ, TEXINPUTS=str(ROOT / 'docs' / 'templates') + ':' + os.environ.get('TEXINPUTS', ''))
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT, env=env)
    if r.returncode: raise RuntimeError(r.stderr[-1500:])
