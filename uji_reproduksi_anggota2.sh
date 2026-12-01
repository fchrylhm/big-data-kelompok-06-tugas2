#!/usr/bin/env bash
# Uji reproduksibilitas oleh anggota kedua (Tugas 4): clone bersih -> lingkungan virtual -> run_all.sh -> bandingkan dengan salinan referensi.
# Pemakaian (Git Bash/Linux/macOS):  bash uji_reproduksi_anggota2.sh [URL_REPO]
# Hasil: berkas hasil_uji_B.md di folder tempat skrip dijalankan -> salin tabelnya ke docs/milestones/tugas-4/laporan_reproduksibilitas.md (Bagian 3).
set -u
URL="${1:-https://github.com/fchrylhm/big-data-kelompok-06-tugas2.git}"
START_DIR="$(pwd)"; OUT="$START_DIR/hasil_uji_B.md"; WORK="$(mktemp -d)"; cd "$WORK" || exit 1
PY="$(command -v python3 || command -v python)"
ok() { [ "$1" -eq 0 ] && echo "ya" || echo "TIDAK (kode $1)"; }
echo ">> clone referensi (A) dan salinan uji (B) dari $URL"
git clone -q "$URL" A && git clone -q "$URL" B || { echo "clone gagal"; exit 1; }
cd B
echo ">> membuat lingkungan virtual dan memasang dependensi"
if [ "${SKIP_VENV:-0}" != "1" ]; then "$PY" -m venv .venv; ACT=".venv/bin/activate"; [ -f "$ACT" ] || ACT=".venv/Scripts/activate"; . "$ACT"; fi
if [ "${SKIP_PIP:-0}" = "1" ]; then PIP_RC=0; else pip install -q -r requirements-lock.txt; PIP_RC=$?; fi
echo ">> menjalankan run_all.sh (beberapa menit)"
T0=$(date +%s); bash run_all.sh > "$WORK/run_all.log" 2>&1; RUN_RC=$?; T1=$(date +%s)
cd ..
echo ">> membandingkan hasil dengan referensi"
python B/src/17_check_repro.py A B > "$WORK/check.txt" 2>&1; CHK_RC=$?
SAMA=$(python - <<'P'
import pandas as pd
d = pd.read_csv("B/tables/t4_uji_reproduksi.csv"); print(f"{(d.status=='SAMA').sum()} SAMA / {(d.status!='SAMA').sum()} BEDA dari {len(d)} berkas")
P
)
{
echo "| Item | Hasil |"; echo "|:----------|:------------------------------|"
echo "| Tanggal dan penguji | $(date '+%d %B %Y') — ${USER:-${USERNAME:-penguji}} |"
echo "| Sistem operasi, Python, jumlah inti CPU | $(uname -sr 2>/dev/null), Python $("$PY" -c 'import platform;print(platform.python_version())'), $("$PY" -c 'import os;print(os.cpu_count())') inti |"
echo "| Instalasi pip install berhasil? | $(ok $PIP_RC) |"
echo "| bash run_all.sh selesai tanpa galat? Waktu? | $(ok $RUN_RC); $((T1-T0)) detik |"
echo "| Hasil 17_check_repro.py | $SAMA |"
echo "| Masalah path, dependensi, atau parameter yang ditemui | $([ $RUN_RC -eq 0 ] && echo 'tidak ada (isi manual bila ada catatan)' || echo "lihat 20 baris terakhir log di bawah") |"
echo "| Perbaikan yang dilakukan | (isi manual bila ada) |"
echo; echo "Berkas BEDA (jika ada):"; echo '```'; grep -E "BEDA|HILANG" "$WORK/check.txt" || echo "(tidak ada)"; echo '```'
[ $RUN_RC -ne 0 ] && { echo; echo "20 baris terakhir log:"; echo '```'; tail -20 "$WORK/run_all.log"; echo '```'; }
} > "$OUT"
echo; cat "$OUT"; echo; echo "Disimpan di: $OUT"
