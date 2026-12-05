"""Profil dosen sebagai dokumen, ranking dosen, penjelasan, dan pertimbangan beban bimbingan."""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from .expand import KELOMPOK, perluas
from .index import InvertedIndex
from .preprocess import preprocess
from .ranking import MODELS, bm25_scores, rank
from .typo import bangun_kosakata, koreksi_query

# Prioritas field (revisi dosen): Pakar > Publikasi > Skripsi. Skor akhir = jumlah (bobot x skor BM25/TF-IDF field itu).
BOBOT_FIELD = {"pakar": 2.0, "publikasi": 1.5, "skripsi": 1.0}

MIN_DIKENAL = 0.35  # minimal porsi kata query (setelah pre-processing) yang ada di data agar dicari

DATA = Path(__file__).resolve().parent.parent / "data"


def using_sample_data(data_dir: Path = DATA) -> bool:
    return not (data_dir / "theses.csv").exists()


def load_data(data_dir: Path = DATA):
    """Pakai data asli di data/ bila ada; kalau tidak, jatuh ke data contoh sintetis di data/sample/."""
    if using_sample_data(data_dir):
        data_dir = data_dir / "sample"
    lecturers = pd.read_csv(data_dir / "lecturers.csv")
    pubs = pd.read_csv(data_dir / "publications.csv")
    theses = pd.read_csv(data_dir / "theses.csv")
    return lecturers, pubs, theses


@dataclass
class Recommender:
    lecturers: pd.DataFrame
    pubs: pd.DataFrame
    theses: pd.DataFrame
    profile: str = "gabungan"  # "publikasi", "gabungan" (publikasi + skripsi), "gabungan+keahlian", atau "prioritas" (field-based)
    bobot_keahlian: int = 1    # berapa kali teks keahlian dosen diulang di profil "gabungan+keahlian"
    bobot_field: dict = None   # bobot per field untuk profil "prioritas"; default BOBOT_FIELD

    def __post_init__(self):
        self.lec_ids = list(self.lecturers["id"])
        self._items = {}  # lecturer_id -> [(sumber, judul)]
        for lid in self.lec_ids:
            items = [("publikasi", t) for t in self.pubs.loc[self.pubs.lecturer_id == lid, "judul"]]
            if self.profile in ("gabungan", "gabungan+keahlian", "prioritas"):
                items += [("skripsi", t) for t in self.theses.loc[self.theses.lecturer_id == lid, "judul"]]
            if self.profile in ("gabungan+keahlian", "prioritas"):
                row = self.lecturers.loc[self.lecturers.id == lid].iloc[0]
                keahlian = ", ".join(str(row.get(c, "")) for c in ("pakar", "rumpun_kbi") if str(row.get(c, "")) not in ("", "nan"))
                if keahlian:
                    items += [("keahlian", keahlian)] * self.bobot_keahlian
            self._items[lid] = items
        texts = {i: " . ".join(t for _, t in self._items[lid]) for i, lid in enumerate(self.lec_ids)}
        self.index = InvertedIndex.build(texts)
        if self.profile == "prioritas":
            self._bangun_field()
        self.kosakata = bangun_kosakata(list(texts.values()) + [" ".join(t.lstrip("-") for t in kel) for kel in KELOMPOK])
        self.load = self.theses.groupby("lecturer_id").size().to_dict()

    def _bangun_field(self):
        """Satu inverted index per field (pakar, publikasi, skripsi). Teks pakar = bidang keahlian + rumpun KBI."""
        self.bobot_field = self.bobot_field or dict(BOBOT_FIELD)
        teks = {f: {} for f in BOBOT_FIELD}
        self._items = {}
        for i, lid in enumerate(self.lec_ids):
            row = self.lecturers.loc[self.lecturers.id == lid].iloc[0]
            pakar = ", ".join(str(row.get(c, "")) for c in ("pakar", "rumpun_kbi") if str(row.get(c, "")) not in ("", "nan"))
            pub = list(self.pubs.loc[self.pubs.lecturer_id == lid, "judul"])
            skr = list(self.theses.loc[self.theses.lecturer_id == lid, "judul"])
            teks["pakar"][i], teks["publikasi"][i], teks["skripsi"][i] = pakar, " . ".join(pub), " . ".join(skr)
            self._items[lid] = ([("keahlian", pakar)] if pakar else []) + [("publikasi", t) for t in pub] + [("skripsi", t) for t in skr]
        self.fidx = {f: InvertedIndex.build(t) for f, t in teks.items()}

    def _skor_field(self, query: str, model: str):
        """Skor dosen = jumlah (bobot field x skor model di field itu). Bobot lebih besar = prioritas lebih tinggi.
        Return (skor_total, rincian) dengan rincian[d] = {field: kontribusi}."""
        total, rincian = {}, {}
        for f, idx in self.fidx.items():
            for d, v in MODELS[model](idx, query).items():
                k = self.bobot_field[f] * v
                total[d] = total.get(d, 0.0) + k
                rincian.setdefault(d, {})[f] = k
        return total, rincian

    def koreksi(self, query: str):
        """Perbaiki typo pada query -> (query_baru, [(asal, pengganti)])."""
        return koreksi_query(query, self.kosakata, self.index)

    def status_query(self, query: str, expand: bool = True) -> str:
        """'ok' bila ada minimal satu term query yang dikenal indeks. Selain itu alasan kenapa tidak bisa dicari:
        'kosong' (tidak ada huruf), 'tanpa_kata_bermakna' (hanya stopword/kata <3 huruf), 'tidak_dikenal' (tak ada kata di data)."""
        if not query or not query.strip():
            return "kosong"
        q = perluas(query)[0] if expand else query
        terms = preprocess(q)
        if not terms:
            return "kosong" if not any(c.isalpha() for c in query) else "tanpa_kata_bermakna"
        dikenal = [t for t in set(terms) if t in self.index.postings]
        if not dikenal:
            return "tidak_dikenal"
        # query yang hanya sedikit katanya dikenal (teks acak/di luar domain) ditolak, bukan dipaksa cocok
        return "ok" if len(dikenal) / len(set(terms)) >= MIN_DIKENAL else "terlalu_sedikit_cocok"

    def cari(self, query: str, model: str = "BM25", k: int = 3, load_weight: float = 0.0,
             expand: bool = True, koreksi: bool = True):
        """Alur lengkap seperti di aplikasi: koreksi typo -> status -> perluasan sinonim/singkatan -> ranking."""
        perubahan = []
        if koreksi:
            query, perubahan = self.koreksi(query)
        status = self.status_query(query, expand)
        hasil = []
        if status == "ok":
            hasil = [r for r in self.recommend(query, model=model, k=k, load_weight=load_weight, expand=expand) if r["skor"] > 0]
        return {"status": status, "query": query, "koreksi": perubahan, "hasil": hasil}

    def recommend(self, query: str, model: str = "BM25", k: int = 3, load_weight: float = 0.0,
                  expand: bool = False):
        """Ranking dosen. load_weight>0 menurunkan skor dosen yang kuotanya hampir penuh.
        expand=True menambahkan sinonim Indonesia-Inggris ke query (src/expand.py)."""
        if expand:
            query = perluas(query)[0]
        rincian = {}
        if self.profile == "prioritas":
            scores, rincian = self._skor_field(query, model)
        else:
            scores = MODELS[model](self.index, query)
        if load_weight > 0:
            quota = dict(zip(self.lecturers["id"], self.lecturers["kuota"]))
            for d in list(scores):
                lid = self.lec_ids[d]
                ratio = min(self.load.get(lid, 0) / max(quota[lid], 1), 1.5)
                scores[d] *= 1 - load_weight * min(ratio, 1.0)
        results = []
        for d, s in rank(scores, k):
            lid = self.lec_ids[d]
            row = self.lecturers.loc[self.lecturers.id == lid].iloc[0]
            results.append({"id": lid, "nama": row["nama"], "bidang": row["bidang"], "skor": s,
                            "rumpun": str(row.get("rumpun_kbi", "") or ""), "pakar": str(row.get("pakar", "") or ""),
                            "beban": f"{self.load.get(lid, 0)}/{row['kuota']}",
                            "field": {f: round(v, 3) for f, v in rincian.get(d, {}).items()}})
        return results

    def explain(self, query: str, lecturer_id: str, top_items: int = 3, top_terms: int = 5,
                expand: bool = False):
        """Kata kunci dan judul (publikasi/skripsi) yang membuat dosen dianggap cocok."""
        if expand:
            query = perluas(query)[0]
        d = self.lec_ids.index(lecturer_id)
        if self.profile == "prioritas":
            gabung = {}
            for f, idx in self.fidx.items():
                _, contrib_f = bm25_scores(idx, query, return_terms=True)
                for t, v in contrib_f.get(d, {}).items():
                    gabung[t] = gabung.get(t, 0.0) + self.bobot_field[f] * v
            term_scores = sorted(gabung.items(), key=lambda x: -x[1])[:top_terms]
        else:
            _, contrib = bm25_scores(self.index, query, return_terms=True)
            term_scores = sorted(contrib.get(d, {}).items(), key=lambda x: -x[1])[:top_terms]
        q_terms = set(preprocess(query))
        scored = []
        for source, title in self._items[lecturer_id]:
            overlap = q_terms & set(preprocess(title))
            if overlap:
                scored.append((len(overlap), source, title, sorted(overlap)))
        scored.sort(key=lambda x: -x[0])
        return {"kata_kunci": [t for t, _ in term_scores],
                "judul_pendukung": [{"sumber": s, "judul": t, "term_cocok": o} for _, s, t, o in scored[:top_items]]}