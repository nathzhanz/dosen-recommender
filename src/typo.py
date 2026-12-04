"""Koreksi typo pada query: kata yang tidak dikenal diganti kata terdekat dari kosakata korpus
(jarak edit lewat difflib). Contoh: 'machine learnong' -> 'machine learning'."""
from collections import Counter
from difflib import SequenceMatcher, get_close_matches

from .expand import perluas
from .preprocess import STOPWORDS, _stem, tokenize

AMBANG = 0.80      # kemiripan minimum (0-1) agar kata dianggap typo dari kata korpus
MIN_PANJANG = 4    # kata lebih pendek dari ini tidak dikoreksi (terlalu ambigu)


def bangun_kosakata(teks_list) -> Counter:
    """Hitung frekuensi kata mentah (belum di-stem) dari seluruh teks korpus."""
    c = Counter()
    for t in teks_list:
        c.update(w for w in tokenize(t) if len(w) >= MIN_PANJANG)
    return c


def _dikenal(kata: str, kosakata: Counter, index) -> bool:
    return (kata in kosakata or kata in STOPWORDS or len(kata) < MIN_PANJANG
            or index.df(_stem(kata)) > 0 or bool(perluas(kata)[1]))


def koreksi_query(query: str, kosakata: Counter, index):
    """Return (query_terkoreksi, [(asal, pengganti), ...]). Kata yang sudah dikenal dibiarkan."""
    kata_korpus = list(kosakata)
    hasil, perubahan = [], []
    for kata in tokenize(query):
        if _dikenal(kata, kosakata, index):
            hasil.append(kata)
            continue
        kandidat = [k for k in get_close_matches(kata, kata_korpus, n=5, cutoff=AMBANG)
                    if abs(len(k) - len(kata)) <= 2 and (k[0] == kata[0] or SequenceMatcher(None, kata, k).ratio() >= 0.88)]
        if kandidat:
            terbaik = max(kandidat, key=lambda k: (round(SequenceMatcher(None, kata, k).ratio(), 2), kosakata[k]))
            hasil.append(terbaik)
            perubahan.append((kata, terbaik))
        else:
            hasil.append(kata)
    return " ".join(hasil), perubahan
