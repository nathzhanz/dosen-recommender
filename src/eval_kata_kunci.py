"""Evaluasi 15 query kata kunci pendek: query benar bila salah satu dosen relevan (penilaian manual) muncul di peringkat yang diuji.
Masukan: eval/query_kata_kunci.csv (query, dosen_relevan dipisah ';', dinilai_oleh). Keluaran: eval/hasil_kata_kunci.csv
Menjalankan: python -m src.eval_kata_kunci"""
from pathlib import Path

import pandas as pd

from .recommender import Recommender, load_data

EVAL = Path(__file__).resolve().parent.parent / "eval"


def run():
    L, P, T = load_data()
    nama = {r.id: r.nama for r in L.itertuples()}

    def id_dari(n):
        n = n.strip().lower()
        for i, x in nama.items():
            if x.lower().split(",")[0].strip() == n or n in x.lower():
                return i
        raise ValueError(f"Dosen tidak ditemukan: {n}")

    q = pd.read_csv(EVAL / "query_kata_kunci.csv", dtype=str).fillna("")
    q["rel"] = q["dosen_relevan"].apply(lambda s: {id_dari(x) for x in s.split(";") if x.strip()})
    konfig = [("Publikasi", "publikasi", False), ("Publikasi + Dosen", "gabungan", False),
              ("Publikasi + Dosen + KBI (tanpa sinonim)", "gabungan+keahlian", False),
              ("Publikasi + Dosen + KBI + sinonim", "gabungan+keahlian", True),
              ("Prioritas field + sinonim (bawaan)", "prioritas", True)]
    rows = []
    for label, profil, exp in konfig:
        rec = Recommender(L, P, T, profile=profil)
        for model in ("TF-IDF", "BM25"):
            ranks = []
            for _, r in q.iterrows():
                order = [x["id"] for x in rec.recommend(r["query"], model=model, k=len(L), expand=exp)]
                pos = [order.index(i) + 1 for i in r["rel"] if i in order]
                ranks.append(min(pos) if pos else None)
            n = len(ranks)
            rows.append({"konfigurasi": label, "model": model, "Success@1": sum(x == 1 for x in ranks) / n,
                         "Success@3": sum(x is not None and x <= 3 for x in ranks) / n,
                         "MRR": sum(1 / x for x in ranks if x) / n})
    df = pd.DataFrame(rows).round(3)
    df.to_csv(EVAL / "hasil_kata_kunci.csv", index=False)
    print(f"{len(q)} query kata kunci")
    print(df.to_string(index=False))


if __name__ == "__main__":
    run()
