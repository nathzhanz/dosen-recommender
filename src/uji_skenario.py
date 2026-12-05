"""Uji skenario positif dan negatif untuk alur pencarian (koreksi typo -> singkatan/sinonim -> ranking).

- Positif: query yang SEHARUSNYA menemukan dosen tertentu. Kunci jawaban diambil dari kolom 'pakar' di data dosen
  (bukan dari keluaran sistem), lulus bila salah satu dosen yang diharapkan ada di top-3.
- Negatif: query kosong, simbol, di luar domain, gibberish, dll. SEHARUSNYA tidak menghasilkan dosen dan tidak error.
Menjalankan: python -m src.uji_skenario   (hasil: eval/hasil_uji_skenario.csv)
"""
from pathlib import Path

import pandas as pd

from .recommender import Recommender, load_data

OUT = Path(__file__).resolve().parent.parent / "eval"


def run(profile: str = "prioritas", model: str = "BM25"):
    lecturers, pubs, theses = load_data()
    rec = Recommender(lecturers, pubs, theses, profile=profile)
    skenario = pd.read_csv(OUT / "uji_skenario.csv", dtype=str, keep_default_na=False)
    rows = []
    for _, s in skenario.iterrows():
        galat = ""
        try:
            out = rec.cari(s["query"], model=model, k=3)
            top3 = [r["nama"] for r in out["hasil"]]
        except Exception as e:  # query aneh tidak boleh membuat aplikasi error
            out, top3, galat = {"status": "error", "koreksi": []}, [], repr(e)
        if s["jenis"] == "positif":
            lulus = any(n in top3 for n in s["diharapkan"].split("|"))
        else:
            lulus = not top3 and not galat
        rows.append({"id": s["id"], "jenis": s["jenis"], "kategori": s["kategori"], "query": s["query"][:60],
                     "status": out["status"], "koreksi": "; ".join(f"{a}>{b}" for a, b in out["koreksi"]),
                     "top3": " | ".join(top3), "lulus": "LULUS" if lulus else "GAGAL", "error": galat})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "hasil_uji_skenario.csv", index=False)
    print(df[["id", "kategori", "query", "status", "top3", "lulus"]].to_string(index=False))
    for j in ("positif", "negatif"):
        d = df[df.jenis == j]
        print(f"{j}: {(d.lulus == 'LULUS').sum()}/{len(d)} lulus")
    return df


if __name__ == "__main__":
    run()