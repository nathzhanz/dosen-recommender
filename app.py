"""Antarmuka web (Streamlit): ide judul atau kata kunci topik -> rekomendasi dosen pembimbing.
Jalankan lokal: streamlit run app.py   |   Untuk web publik: lihat DEPLOY.md
"""
import html
import re

import streamlit as st

from src.expand import perluas
from src.preprocess import STOPWORDS, preprocess, tokenize
from src.recommender import Recommender, load_data, using_sample_data

st.set_page_config(page_title="Pembimbing.in · Rekomendasi Dosen Pembimbing UNJ", page_icon="◐", layout="centered")

SATUDATA = "https://satudata.unj.ac.id/kepegawaian-dan-umum/temukan-pegawai"
PROFIL = {"Prioritas field: Pakar > Publikasi > Skripsi": "prioritas",
          "Publikasi": "publikasi",
          "Publikasi + Dosen (skripsi bimbingan)": "gabungan",
          "Publikasi + Dosen + KBI (pakar)": "gabungan+keahlian"}
PROFIL_PERBANDINGAN = ["Prioritas field: Pakar > Publikasi > Skripsi", "Publikasi",
                       "Publikasi + Dosen (skripsi bimbingan)", "Publikasi + Dosen + KBI (pakar)"]
PESAN_STATUS = {
    "kosong": "Query tidak berisi kata. Tulis ide judul atau kata kunci dengan huruf.",
    "tanpa_kata_bermakna": "Query hanya berisi kata umum (stopword) atau kata sangat pendek. Tambahkan kata kunci topik.",
    "tidak_dikenal": "Tidak ada kata pada query yang ada di data dosen. Coba kata kunci lain (misalnya: jaringan, citra, UI/UX).",
    "terlalu_sedikit_cocok": "Sebagian besar kata pada query tidak ada di data dosen, sehingga tidak ada rekomendasi yang bisa dipertanggungjawabkan. Coba pakai kata kunci topik yang lebih spesifik.",
}
CONTOH = {
    "Sentimen media sosial": "analisis sentimen media sosial menggunakan machine learning",
    "UI/UX aplikasi": "perancangan UI/UX aplikasi pembelajaran dengan metode user centered design",
    "Jaringan & keamanan": "keamanan jaringan komputer pada infrastruktur kampus",
    "Prediksi penyakit": "prediksi penyakit menggunakan algoritma klasifikasi",
    "E-modul interaktif": "pengembangan e-modul interaktif untuk pembelajaran",
}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,700;1,9..144,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
:root{--paper:#F7F2E8;--card:#FFFDF8;--ink:#17261F;--mute:#6B746E;--line:#E4D9C3;--forest:#0F4A3A;
      --forest2:#1C6B55;--clay:#C9522F;--sand:#EFE6D2;--gold:#D9A441;}
html,body,[class*="css"],.stApp{font-family:'Plus Jakarta Sans',system-ui,sans-serif;color:var(--ink);}
.stApp{background:var(--paper);
  background-image:radial-gradient(circle at 100% 0,rgba(201,82,47,.10),transparent 34%),
                   radial-gradient(circle at 0 12%,rgba(15,74,58,.09),transparent 30%);}
header[data-testid="stHeader"],#MainMenu,footer,[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none!important;}
.block-container{max-width:820px;padding:1.4rem 1.1rem 3rem;}
h1,h2,h3,.serif{font-family:'Fraunces',Georgia,serif!important;letter-spacing:-.01em;}

/* hero */
.brand{display:flex;align-items:center;gap:.55rem;font-weight:700;font-size:.95rem;color:var(--forest);}
.brand i{width:26px;height:26px;border-radius:50%;background:conic-gradient(var(--forest) 0 50%,var(--clay) 0);display:inline-block;}
.brand span{font-weight:500;color:var(--mute);margin-left:.4rem;font-size:.8rem;}
.hero .h1{font-family:'Fraunces',Georgia,serif;font-weight:700;font-size:clamp(2.1rem,6.2vw,3.35rem);line-height:1.04;margin:1.6rem 0 .9rem;font-weight:700;color:var(--ink);}
.hero .h1 em{font-style:italic;font-weight:500;color:var(--clay);}
.hero p{font-size:1.02rem;line-height:1.6;color:var(--mute);max-width:36rem;margin:0 0 1.4rem;}
.stats{display:flex;gap:1.6rem;flex-wrap:wrap;padding:.9rem 0 1.2rem;border-top:1px solid var(--line);margin-top:.4rem;}
.stats div b{display:block;font-family:'Fraunces',serif;font-size:1.6rem;color:var(--forest);line-height:1;}
.stats div span{font-size:.74rem;color:var(--mute);text-transform:uppercase;letter-spacing:.07em;}

/* input */
[data-testid="stTabs"] [role="tablist"]{gap:.35rem;border:none;background:var(--sand);padding:.3rem;border-radius:14px;width:fit-content;}
[data-testid="stTabs"] [role="tab"]{border-radius:10px;padding:.45rem 1rem;height:auto;font-weight:600;color:var(--mute);}
[data-testid="stTabs"] [role="tab"][aria-selected="true"]{background:var(--card);color:var(--forest);box-shadow:0 1px 3px rgba(23,38,31,.12);}
[data-testid="stTabs"] .react-aria-SelectionIndicator,[data-testid="stTabs"] [data-baseweb="tab-highlight"],[data-testid="stTabs"] [data-baseweb="tab-border"],[data-testid="stTabs"] [role="tablist"]>div:last-child:not([role="tab"]){display:none!important;}
[data-testid="stTabs"] [role="tab"] p{font-size:.92rem;}
.stTextArea textarea,[data-baseweb="select"]>div,[data-baseweb="input"]{background:var(--card)!important;border:1.5px solid var(--line)!important;border-radius:14px!important;}
.stTextArea textarea{font-size:1.02rem;padding:.9rem 1rem;}
.stTextArea textarea:focus{border-color:var(--forest)!important;box-shadow:0 0 0 3px rgba(15,74,58,.13)!important;}
button[kind="primary"],[data-testid="stBaseButton-primary"],[data-testid="stBaseButton-primaryFormSubmit"]{
  background:var(--forest)!important;border:none!important;color:#fff!important;border-radius:14px!important;
  padding:.7rem 1.2rem!important;font-weight:700!important;letter-spacing:.01em;transition:transform .12s,background .12s;}
button[kind="primary"]:hover,[data-testid="stBaseButton-primaryFormSubmit"]:hover{background:var(--clay)!important;transform:translateY(-1px);}
[data-testid="stPills"] button{border-radius:999px!important;border:1.5px solid var(--line)!important;background:var(--card)!important;font-size:.82rem;}
[data-testid="stPills"] button[aria-checked="true"],[data-testid="stPills"] button[aria-pressed="true"]{background:var(--forest)!important;color:#fff!important;border-color:var(--forest)!important;}
[data-testid="stExpander"]{border:1.5px solid var(--line);border-radius:16px;background:rgba(255,253,248,.7);}
[data-testid="stExpander"] summary{font-weight:600;}
[data-testid="stCaptionContainer"]{color:var(--mute);}

/* hasil */
.sec{display:flex;align-items:baseline;justify-content:space-between;gap:1rem;margin:1.6rem 0 .8rem;flex-wrap:wrap;}
.sec h2{font-size:1.55rem;margin:0;}
.sec small{color:var(--mute);font-size:.82rem;}
.syn{font-size:.82rem;color:var(--mute);margin-bottom:.8rem;}
[class*="st-key-card-"]{background:var(--card);border:1.5px solid var(--line);border-radius:22px;padding:1.25rem 1.3rem 1rem;
  box-shadow:0 6px 22px -14px rgba(23,38,31,.35);margin-bottom:.9rem;}
[class*="st-key-card-1-"]{border-color:var(--forest);box-shadow:0 10px 30px -14px rgba(15,74,58,.55);}
.top{display:flex;gap:1rem;align-items:center;}
.no{font-family:'Fraunces',serif;font-size:2.7rem;font-weight:700;line-height:1;color:var(--line);min-width:3.1rem;}
[class*="st-key-card-1-"] .no{color:var(--clay);}
.who{flex:1;min-width:0;}
.who .nm{font-family:'Fraunces',serif;font-size:1.28rem;font-weight:700;line-height:1.2;}
.who .pr{font-size:.82rem;color:var(--mute);margin-top:.15rem;}
.badge{display:inline-block;background:var(--clay);color:#fff;font-size:.68rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  padding:.18rem .55rem;border-radius:999px;margin-bottom:.35rem;}
.ring{--p:50;width:66px;height:66px;border-radius:50%;flex:none;display:grid;place-items:center;
  background:conic-gradient(var(--forest) calc(var(--p)*1%),var(--sand) 0);}
.ring b{width:50px;height:50px;border-radius:50%;background:var(--card);display:grid;place-items:center;font-size:.86rem;color:var(--forest);}
.meta{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin:1rem 0 .2rem;}
@media(max-width:560px){.meta{grid-template-columns:1fr;gap:.6rem}.no{font-size:2.1rem;min-width:2.3rem}.ring{width:56px;height:56px}.ring b{width:42px;height:42px;font-size:.78rem}}
.lbl{font-size:.7rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin:.75rem 0 .3rem;}
.meta .lbl{margin-top:0}
.track{height:9px;border-radius:9px;background:var(--sand);overflow:hidden;}
.track>div{height:100%;border-radius:9px;}
.chip{display:inline-block;padding:.2rem .65rem;margin:0 .3rem .3rem 0;border-radius:8px;font-size:.78rem;background:var(--sand);color:#3b463f;}
.chip.cocok{background:rgba(15,74,58,.14);color:var(--forest);font-weight:700;box-shadow:inset 0 0 0 1px rgba(15,74,58,.35);}
.chip.rumpun{background:rgba(201,82,47,.12);color:#9a3a1f;font-weight:600;}
.chip.kata{background:transparent;box-shadow:inset 0 0 0 1px var(--line);font-family:ui-monospace,Menlo,monospace;font-size:.74rem;}
[class*="st-key-card-"] [data-testid="stLinkButton"] a{border-radius:12px;border:1.5px solid var(--line);background:transparent;font-size:.82rem;font-weight:600;color:var(--forest);}
[class*="st-key-card-"] [data-testid="stLinkButton"] a:hover{border-color:var(--forest);background:rgba(15,74,58,.06);}
.foot{margin-top:2.2rem;padding-top:1.1rem;border-top:1px solid var(--line);font-size:.78rem;color:var(--mute);line-height:1.6;}

/* paksa tampilan terang walau HP/browser memakai mode gelap */
:root,.stApp{color-scheme:light;}
.stApp,.stApp p,.stApp label,.stApp li,.stApp span,[data-testid="stWidgetLabel"] *,[data-testid="stMarkdownContainer"] *{color:var(--ink);}
[data-testid="stCaptionContainer"] *,.stApp small{color:var(--mute)!important;}
[data-testid="stExpander"] details,[data-testid="stExpander"] summary{background:transparent!important;color:var(--ink)!important;}
[data-testid="stExpander"] summary *{color:var(--ink)!important;}
[data-baseweb="select"] *,[data-baseweb="input"] *{color:var(--ink)!important;}
[data-baseweb="select"] > div{background:var(--card)!important;}
[data-baseweb="popover"],[data-baseweb="popover"] ul,[data-baseweb="popover"] li,[data-baseweb="menu"]{background:var(--card)!important;color:var(--ink)!important;}
[data-baseweb="tag"]{background:var(--sand)!important;}
[data-testid="stPills"] button,[data-testid="stPills"] button *{color:var(--ink)!important;background:var(--card)!important;}
[data-testid="stPills"] button[aria-checked="true"],[data-testid="stPills"] button[aria-checked="true"] *,[data-testid="stPills"] button[aria-pressed="true"],[data-testid="stPills"] button[aria-pressed="true"] *{background:var(--forest)!important;color:#fff!important;}
.stTextArea textarea,.stTextInput input{color:var(--ink)!important;-webkit-text-fill-color:var(--ink)!important;}
.stTextArea textarea::placeholder{color:var(--mute)!important;-webkit-text-fill-color:var(--mute)!important;}
button[kind="primary"] *,button[kind="primaryFormSubmit"] *,[data-testid="stBaseButton-primary"] *,[data-testid="stBaseButton-primaryFormSubmit"] *{color:#fff!important;}
[data-testid="stCheckbox"] span[data-baseweb="checkbox"] > span{background:var(--card)!important;border:1.5px solid var(--forest)!important;}
[data-testid="stSlider"] [role="slider"]{background:var(--forest)!important;}
[data-testid="stSlider"] [data-testid="stThumbValue"]{color:var(--forest)!important;}
[data-testid="stRadio"] [data-baseweb="radio"] > div:first-child{background:var(--card)!important;border-color:var(--forest)!important;}
[data-testid="stToggle"] [data-baseweb="checkbox"] > div{background:var(--line)!important;}
[data-testid="stToggle"] input:checked ~ div,[data-testid="stToggle"] label:has(input:checked) [data-baseweb="checkbox"] > div:first-child{background:var(--forest)!important;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

@st.cache_resource
def get_recommender(profile: str):
    lecturers, pubs, theses = load_data()
    return Recommender(lecturers, pubs, theses, profile=profile)


@st.cache_data
def statistik():
    l, p, t = load_data()
    return len(l), len(p), len(t)


@st.cache_data
def daftar_topik():
    """Topik dari kolom 'pakar' (bidang keahlian) semua dosen, diurutkan dari yang paling umum."""
    lecturers, _, _ = load_data()
    hitung = {}
    if "pakar" in lecturers.columns:
        for teks in lecturers["pakar"].dropna():
            for t in str(teks).split(","):
                t = t.strip()
                if len(t) > 2:
                    hitung[t] = hitung.get(t, 0) + 1
    return [t for t, _ in sorted(hitung.items(), key=lambda x: (-x[1], x[0].lower()))]


@st.cache_data
def daftar_filter():
    lecturers, _, _ = load_data()
    prodi = sorted({p.strip() for b in lecturers["bidang"].dropna() for p in str(b).replace("Prodi", "").split(",") if p.strip()})
    rumpun = sorted({str(r) for r in lecturers.get("rumpun_kbi", []) if str(r) not in ("", "nan")})
    return prodi, rumpun



n_dosen, n_pub, n_skripsi = statistik()
st.markdown(
    '<div class="hero"><div class="brand"><i></i>Pembimbing.in<span>Prodi Sistem dan Teknologi Informasi · UNJ</span></div>'
    '<div class="h1">Temukan dosen yang paling <em>nyambung</em> dengan topik skripsimu.</div>'
    '<p>Tulis ide judul atau pilih topik. Sistem mencocokkannya dengan publikasi, skripsi yang pernah dibimbing, '
    'dan bidang keahlian dosen, lalu menampilkan alasannya.</p>'
    f'<div class="stats"><div><b>{n_dosen}</b><span>Dosen</span></div><div><b>{n_pub}</b><span>Publikasi</span></div>'
    f'<div><b>{n_skripsi}</b><span>Skripsi</span></div></div></div>', unsafe_allow_html=True)

# ---------- Input ----------
st.session_state.setdefault("query", "")
st.session_state.setdefault("dicari", False)
st.session_state.setdefault("topik", [])

tab_judul, tab_topik = st.tabs(["Tulis ide judul", "Pilih topik"])
with tab_judul:
    st.caption("Belum ada ide? Coba salah satu:")
    pil = st.pills("Contoh", list(CONTOH), label_visibility="collapsed", key="pil_contoh")
    if pil:
        st.session_state["query"] = CONTOH[pil]
        st.session_state["dicari"] = True
        st.session_state["mode"] = "judul"
    with st.form("form_judul", border=False):
        st.text_area("Ide judul atau topik skripsi", key="query", height=90,
                     placeholder="contoh: klasifikasi citra penyakit daun menggunakan CNN, atau cukup: keamanan jaringan")
        if st.form_submit_button("Cari dosen pembimbing →", type="primary", use_container_width=True):
            st.session_state["dicari"] = True
            st.session_state["mode"] = "judul"
with tab_topik:
    st.caption("Pilih satu atau beberapa topik, tidak perlu menulis judul lengkap.")
    with st.form("form_topik", border=False):
        topik_dipilih = st.multiselect("Topik", daftar_topik(), key="topik", placeholder="Ketik atau pilih topik",
                                       label_visibility="collapsed")
        if st.form_submit_button("Cari dosen pembimbing →", type="primary", use_container_width=True):
            st.session_state["dicari"] = True
            st.session_state["mode"] = "topik"

# ---------- Pengaturan ----------
with st.expander("Atur pencarian (model, profil, filter)"):
    c1, c2 = st.columns(2)
    model = c1.radio("Model ranking", ["BM25", "TF-IDF"], horizontal=True,
                     help="Dua cara memberi skor kecocokan kata. Pada evaluasi kami BM25 sedikit lebih baik.")
    profil_label = c2.selectbox("Profil dosen", list(PROFIL), index=0,
                                help="Prioritas field (bawaan): skor = 2 x Pakar/KBI + 1,5 x Publikasi + 1 x Skripsi. "
                                     "Profil lain menggabungkan teks ke satu dokumen per dosen.")
    sinonim = st.toggle("Perluas dengan sinonim Indonesia-Inggris", value=True,
                        help="Contoh: 'sentimen' juga mencari 'sentiment'. Membantu bila kata di query berbeda dari judul.")
    koreksi_on = st.toggle("Koreksi typo otomatis", value=True,
                           help="Contoh: 'machine learnong' otomatis dibaca 'machine learning'. Kata yang tidak ada di data dicocokkan ke kata terdekat.")
    c3, c4 = st.columns(2)
    k = c3.slider("Jumlah dosen", 1, 10, 3)
    load_w = c4.slider("Pertimbangan beban bimbingan", 0.0, 1.0, 0.0, 0.05,
                       help="0 = abaikan beban. Makin besar, dosen yang kuotanya hampir penuh makin turun peringkatnya.")
    prodi_opsi, rumpun_opsi = daftar_filter()
    f1, f2 = st.columns(2)
    f_prodi = f1.multiselect("Filter prodi", prodi_opsi, placeholder="Semua prodi")
    f_rumpun = f2.multiselect("Filter rumpun KBI", rumpun_opsi, placeholder="Semua rumpun")
    bandingkan = st.checkbox("Bandingkan semua profil (Publikasi, + Dosen, + KBI, Prioritas)")
    st.caption("Kuota bimbingan diambil dari data dosen (dosen.csv). Beban = jumlah skripsi yang pernah dibimbing di repositori.")

mode = st.session_state.get("mode", "judul")
query = st.session_state["query"].strip() if mode == "judul" else ", ".join(st.session_state["topik"])


# ---------- Tampilan hasil ----------
def chip(teks, kelas=""):
    return f'<span class="chip {kelas}">{html.escape(teks)}</span>'


def warna_beban(rasio):
    return "#3E8E5A" if rasio < 0.6 else ("#D9A441" if rasio < 1 else "#C9522F")


def tampilkan(rec, results, query, bersih_k, kolom_sempit=False):
    if not results:
        st.warning("Tidak ada dosen yang cocok. Coba kata kunci lain atau longgarkan filter.")
        return
    q_terms = set(preprocess(perluas(query)[0] if sinonim else query))
    top = results[0]["skor"] or 1.0
    uid = st.session_state.setdefault("_uid", 0)
    st.session_state["_uid"] = uid + 1
    for i, r in enumerate(results[:bersih_k], 1):
        with st.container(key=f"card-{i}-{uid}"):
            terpakai, kuota = (int(x) for x in r["beban"].split("/"))
            rasio = terpakai / max(kuota, 1)
            pct = min(r["skor"] / top, 1) * 100
            badge = '<div class="badge">Paling cocok</div>' if i == 1 else ""
            st.markdown(
                f'<div class="top"><div class="no">{i:02d}</div>'
                f'<div class="who">{badge}<div class="nm">{html.escape(r["nama"])}</div>'
                f'<div class="pr">{html.escape(r["bidang"])}</div></div>'
                f'<div class="ring" style="--p:{pct:.0f}" title="Skor {r["skor"]:.2f}"><b>{pct:.0f}%</b></div></div>'
                f'<div class="meta"><div><div class="lbl">Kecocokan · skor {r["skor"]:.2f}</div>'
                f'<div class="track"><div style="width:{pct:.0f}%;background:var(--forest)"></div></div></div>'
                f'<div><div class="lbl">Beban bimbingan · {r["beban"]}{" (melebihi kuota)" if terpakai > kuota else ""}</div>'
                f'<div class="track"><div style="width:{min(rasio, 1) * 100:.0f}%;background:{warna_beban(rasio)}"></div></div></div></div>',
                unsafe_allow_html=True)
            fl = r.get("field") or {}
            if fl and sum(fl.values()) > 0:
                tot = sum(fl.values())
                warna = {"pakar": "#0F4A3A", "publikasi": "#D9A441", "skripsi": "#C9522F"}
                nama_f = {"pakar": "Pakar/KBI", "publikasi": "Publikasi", "skripsi": "Skripsi (dosen)"}
                bar = "".join(f'<div style="width:{fl.get(f, 0) / tot * 100:.1f}%;background:{warna[f]}"></div>' for f in warna)
                leg = "".join(f'<span class="chip kata"><span style="color:{warna[f]}">●</span> {nama_f[f]} {fl.get(f, 0) / tot:.0%}</span>'
                              for f in warna)
                st.markdown('<div class="lbl">Sumber kecocokan (prioritas Pakar > Publikasi > Skripsi)</div>'
                            f'<div class="track" style="display:flex">{bar}</div><div style="margin-top:.4rem">{leg}</div>',
                            unsafe_allow_html=True)
            if r["rumpun"]:
                st.markdown('<div class="lbl">Rumpun KBI</div>' + chip(r["rumpun"], "rumpun"), unsafe_allow_html=True)
            if r["pakar"]:
                chips = ""
                for t in (x.strip() for x in r["pakar"].split(",") if x.strip()):
                    cocok = bool(q_terms & set(preprocess(t)))
                    chips += chip(t, "cocok" if cocok else "")
                st.markdown('<div class="lbl">Bidang keahlian · hijau = cocok dengan pencarianmu</div>' + chips,
                            unsafe_allow_html=True)
            ex = rec.explain(query, r["id"], expand=sinonim)
            if ex["kata_kunci"]:
                st.markdown('<div class="lbl">Kata kunci yang cocok</div>' +
                            "".join(chip(t, "kata") for t in ex["kata_kunci"]), unsafe_allow_html=True)
            if ex["judul_pendukung"]:
                with st.expander(f"Judul pendukung ({len(ex['judul_pendukung'])})"):
                    for it in ex["judul_pendukung"]:
                        st.write(f"- ({it['sumber']}) {it['judul']}")
            st.link_button("Cari profil di satudata UNJ ↗", SATUDATA, help=f"Di halaman itu, ketik nama: {r['nama']}")


def hasil_untuk(label_profil):
    rec = get_recommender(PROFIL[label_profil])
    semua = rec.recommend(query, model=model, k=24, load_weight=load_w, expand=sinonim)
    if f_prodi:
        semua = [r for r in semua if any(p in r["bidang"] for p in f_prodi)]
    if f_rumpun:
        semua = [r for r in semua if r["rumpun"] in f_rumpun]
    return rec, [r for r in semua if r["skor"] > 0]


if st.session_state["dicari"] and not query:
    st.info("Tulis ide judul, pilih contoh, atau pilih minimal satu topik.")
elif st.session_state["dicari"] and query:
    if koreksi_on:
        query, perubahan = get_recommender("gabungan+keahlian").koreksi(query)
        if perubahan:
            st.markdown('<div class="syn">Typo dikoreksi otomatis: ' +
                        ", ".join(f"<s>{html.escape(a)}</s> → <b>{html.escape(b)}</b>" for a, b in perubahan) +
                        f'. Mencari: <i>{html.escape(query)}</i></div>', unsafe_allow_html=True)
    rec0 = get_recommender("prioritas")
    status = rec0.status_query(query, sinonim)
    # pre-processing query: ditampilkan supaya proses di balik pencarian transparan
    tok = tokenize(query)
    tanpa_stop = [t for t in tok if t not in STOPWORDS and len(t) >= 3]
    perluasan = perluas(query)[1] if sinonim else []
    if perluasan:
        st.markdown('<div class="syn">Sinonim/singkatan yang ikut dicari: ' + html.escape(", ".join(perluasan)) + '</div>',
                    unsafe_allow_html=True)
    if status != "ok":
        st.warning(PESAN_STATUS.get(status, "Query tidak bisa diproses."))
    elif bandingkan:
        st.info(f"Perbandingan profil untuk query yang sama (model: {model}).")
        for tab, lbl in zip(st.tabs(PROFIL_PERBANDINGAN), PROFIL_PERBANDINGAN):
            with tab:
                rec, res = hasil_untuk(lbl)
                tampilkan(rec, res, query, k)
    else:
        st.markdown(f'<div class="sec"><h2>Rekomendasi untukmu</h2><small>{model} · {html.escape(profil_label.lower())}</small></div>',
                    unsafe_allow_html=True)
        rec, res = hasil_untuk(profil_label)
        tampilkan(rec, res, query, k)

st.markdown('<div class="foot">Data: judul publikasi (Scopus, Google Scholar, Garuda, SINTA), judul skripsi di repositori UNJ '
            '(tanpa nama mahasiswa), dan data dosen. Hasil adalah saran awal, bukan keputusan. '
            'Proyek mata kuliah Temu Kembali Informasi, Prodi Sistem dan Teknologi Informasi, UNJ.</div>', unsafe_allow_html=True)
