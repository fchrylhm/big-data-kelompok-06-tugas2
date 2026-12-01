#!/usr/bin/env bash
# Menjalankan seluruh pipeline dari data mentah sampai dokumen. Jalankan dari akar repositori: bash run_all.sh
set -euo pipefail
cd "$(dirname "$0")/src"
for s in 01_acquire 02_profile 03_clean 04_eda 05_data_dictionary 07_split 08_models 09_error_analysis \
         10_importance 11_sensitivity 12_clustering 13_fairness 14_privacy; do
  echo "== $s"; python "$s.py"
done
# Dokumen PDF (laporan Tugas 3, artikel, slide) membutuhkan pandoc + xelatex; opsional.
if command -v pandoc >/dev/null && command -v xelatex >/dev/null; then
  python 15_build_t3.py; python 16_build_t4.py; python 18_build_t4_extra.py
else
  echo "pandoc/xelatex tidak ditemukan: pembuatan dokumen PDF dilewati (hasil analisis tetap lengkap)."
fi
