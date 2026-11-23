"""Membandingkan keluaran jalan-ulang dengan keluaran referensi (tabel CSV, data terolah, parameter).
Pemakaian: python 17_check_repro.py <akar_repo_referensi> <akar_repo_hasil_jalan_ulang>
Keluaran: ringkasan di layar + tables/t4_uji_reproduksi.csv pada repo hasil jalan ulang."""
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd

ref, new = Path(sys.argv[1]), Path(sys.argv[2])
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
rows = []
for p in sorted((ref / "tables").glob("*.csv")):
    q = new / "tables" / p.name
    if not q.exists(): rows.append((p.name, "tabel", "HILANG", "")); continue
    a, b = pd.read_csv(p), pd.read_csv(q)
    if a.shape != b.shape or list(a.columns) != list(b.columns): rows.append((p.name, "tabel", "BEDA BENTUK", f"{a.shape} vs {b.shape}")); continue
    num = a.select_dtypes("number").columns; mx = 0.0
    for c in num: mx = max(mx, float(np.nanmax(np.abs(a[c].astype(float).values - b[c].astype(float).values))) if len(a) else 0)
    same_text = all((a[c].fillna("_") == b[c].fillna("_")).all() for c in a.columns.difference(num))
    rows.append((p.name, "tabel", "SAMA" if mx < 1e-9 and same_text else "BEDA", f"selisih maks {mx:.2e}"))
for n in ["student_performance_clean.csv", "student_performance_model_ready.csv", "split_assignment.csv"]:
    a, b = ref / "data/processed" / n, new / "data/processed" / n
    if a.exists() and b.exists(): rows.append((n, "data terolah", "SAMA" if sha(a) == sha(b) else "BEDA", f"SHA-256 {sha(b)[:12]}"))
rows.append(("StudentPerformanceFactors.csv", "data mentah", "SAMA" if sha(ref / "data/raw/StudentPerformanceFactors.csv") == sha(new / "data/raw/StudentPerformanceFactors.csv") else "BEDA", ""))
pa, pb = (json.loads((r / "docs/milestones/tugas-3/params.json").read_text()) for r in (ref, new))
for d in (pa, pb): d.pop("waktu_jalan_detik", None)
rows.append(("params.json", "parameter", "SAMA" if pa == pb else "BEDA", "kecuali waktu jalan"))
nf = lambda r: len(list((r / "figures").glob("*.png")))
rows.append(("figures/*.png", "gambar", "SAMA" if nf(ref) == nf(new) else "BEDA", f"{nf(ref)} vs {nf(new)} berkas"))
out = pd.DataFrame(rows, columns=["berkas", "jenis", "status", "keterangan"]); out.to_csv(new / "tables" / "t4_uji_reproduksi.csv", index=False)
print(out.groupby(["jenis", "status"]).size()); print(out[out.status != "SAMA"].to_string(index=False))
