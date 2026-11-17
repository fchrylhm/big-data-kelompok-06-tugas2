"""Akuisisi data: unduh (jika perlu), verifikasi checksum, dan catat metadata akuisisi.

Penggunaan:
    python src/01_acquire.py            # verifikasi berkas di data/raw/ (unduh bila belum ada)
Data mentah TIDAK diubah; skrip hanya membaca dan mencatat.
"""
import datetime as dt
import hashlib
import json
import shutil
import sys

import pandas as pd

from config import (DATASET_SLUG, DATASET_URL, EXPECTED_SHA256, LICENSE, RAW, RAW_LOG)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download():
    """Unduh via kagglehub (perlu koneksi + kredensial Kaggle bila diminta)."""
    import kagglehub  # pip install kagglehub
    path = kagglehub.dataset_download(DATASET_SLUG)
    src = next(p for p in __import__("pathlib").Path(path).rglob("*.csv"))
    RAW.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(src, RAW)
    return str(path)


def main():
    method, kaggle_path = "verifikasi berkas lokal di data/raw/", None
    if not RAW.exists():
        kaggle_path = download()
        method = f"kagglehub.dataset_download('{DATASET_SLUG}')"
    digest = sha256(RAW)
    df = pd.read_csv(RAW)
    log = {
        "dataset": "Student Performance Factors",
        "publisher": "Kaggle - lainguyn123",
        "url": DATASET_URL,
        "license": LICENSE,
        "tanggal_akses_pertama": "2026-09-06 (Tugas 1)",
        "tanggal_verifikasi_ulang": dt.date.today().isoformat(),
        "metode": method,
        "parameter": {"slug": DATASET_SLUG, "berkas": RAW.name, "encoding": "utf-8",
                      "pemisah": ",", "akhir_baris": "CRLF"},
        "versi_kaggle": "ISI MANUAL dari halaman dataset (nomor versi tidak tersimpan di dalam berkas CSV)",
        "ukuran_byte": RAW.stat().st_size,
        "jumlah_baris": int(df.shape[0]),
        "jumlah_kolom": int(df.shape[1]),
        "sha256": digest,
        "sha256_sesuai_harapan": digest == EXPECTED_SHA256,
    }
    RAW_LOG.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(log, indent=2, ensure_ascii=False))
    if digest != EXPECTED_SHA256:
        print("PERINGATAN: checksum berbeda dari acuan. Periksa versi dataset.", file=sys.stderr)


if __name__ == "__main__":
    main()
