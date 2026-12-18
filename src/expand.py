"""Perluasan query dengan sinonim Indonesia-Inggris, supaya pencarian tidak harus sama persis dengan judul.

Cara kerja: setiap kelompok berisi istilah yang setara. Kalau query memuat salah satu istilah,
istilah lain dalam kelompok yang sama ditambahkan ke query. Kamus ini kecil dan ditulis tangan
(bidang informatika/TI), jadi mudah dibaca dan diubah anggota kelompok.
Istilah berawalan "-" hanya memicu perluasan dan tidak ditambahkan ke query (terlalu umum, bisa membuat hasil melenceng).
"""
import re

KELOMPOK = [
    ("sentimen", "sentiment", "-opini", "opinion"),
    ("komputasi awan", "cloud computing"),
    ("jaringan komputer", "computer network", "-networking", "-network", "jarkom"),
    ("keamanan jaringan", "network security", "cybersecurity", "keamanan siber", "cyber security"),
    ("keamanan informasi", "information security", "kriptografi", "cryptography", "enkripsi", "encryption"),
    ("kecerdasan buatan", "artificial intelligence", "-artificial", "ai"),
    ("-pembelajaran mesin", "machine learning", "deep learning", "ml", "dl"),
    ("penambangan data", "data mining", "-mining"),
    ("klasifikasi", "classification"),
    ("klaster", "clustering", "pengelompokan", "cluster"),
    ("prediksi", "prediction", "peramalan", "forecasting"),
    ("basis data", "database"),
    ("antarmuka pengguna", "user interface", "uiux" "ui ux", "ui/ux", "pengalaman pengguna", "user experience",
     "usability", "ux", "-kegunaan", "-user centered design"),
    ("sistem pendukung keputusan", "decision support system", "spk", "dss"),
    ("sistem pakar", "expert system"),
    ("pengolahan citra", "image processing", "citra", "visi komputer", "computer vision"),
    ("pengolahan bahasa alami", "natural language processing", "nlp", "-teks", "text mining"),
    ("realitas tertambah", "augmented reality", "realitas virtual", "virtual reality", "ar", "vr"),
    ("internet of things", "iot", "internet benda", "-sensor", "iiot"),
    ("e-learning", "pembelajaran daring", "online learning", "pembelajaran elektronik", "e-modul", "emodul"),
    ("media pembelajaran", "learning media", "teknologi pendidikan", "educational technology", "-pendidikan"),
    ("rekayasa perangkat lunak", "software engineering", "pengembangan perangkat lunak", "-software", "rpl", "sdlc"),
    ("manajemen proyek", "project management"),
    ("tata kelola", "governance", "audit sistem informasi", "information system audit"),
    ("sistem informasi", "information system", "si"),
    ("sistem informasi geografis", "geographic information system", "gis", "sig"),
    ("sistem informasi manajemen", "management information system", "sim", "mis"),
    ("interaksi manusia dan komputer", "human computer interaction", "hci", "imk"),
    ("jaringan saraf tiruan", "neural network", "ann", "cnn", "rnn", "lstm", "-saraf"),
    ("pengenalan karakter optik", "optical character recognition", "ocr"),
    ("pengenalan wajah", "face recognition", "-wajah"),
    ("sistem manajemen pembelajaran", "learning management system", "lms", "mooc"),
    ("usaha mikro kecil dan menengah", "umkm", "-usaha kecil"),
    ("teknologi informasi dan komunikasi", "information and communication technology", "tik", "ict"),
    ("manajemen hubungan pelanggan", "customer relationship management", "crm"),
    ("perencanaan sumber daya perusahaan", "enterprise resource planning", "erp"),
    ("pohon keputusan", "decision tree", "random forest", "-pohon"),
    ("mesin vektor pendukung", "support vector machine", "svm"),
    ("tetangga terdekat", "nearest neighbor", "knn", "k nearest neighbor"),
    ("jaringan area lokal", "local area network", "lan", "wan"),
    ("antarmuka pemrograman aplikasi", "application programming interface", "api"),
    ("manajemen pengetahuan", "knowledge management"),
    ("chatbot", "asisten virtual", "retrieval augmented generation", "rag"),
    ("temu kembali informasi", "information retrieval", "-pencarian", "search engine", "tki", "ir"),
    ("data besar", "big data", "sains data", "data science"),
    ("pemerintahan elektronik", "e-government", "smart government", "it government"),
    ("aplikasi seluler", "mobile application", "android", "aplikasi mobile"),
    ("situs web", "website", "web engineering", "aplikasi web"),
    ("jaringan sensor nirkabel", "wireless sensor network", "nirkabel", "wireless", "wsn"),
    ("gamifikasi", "gamification", "permainan edukasi", "game edukasi", "-game"),
    ("animasi", "animation", "multimedia"),
    ("antarmuka pengguna", "user interface", "ui ux", "uiux", "ui/ux","user experience", "pengalaman pengguna", "usability", "kegunaan", "user centered design", "user-centered design", "user centered", "user experience design", "ux design", "ui design", "interface design", "interaction design", "desain antarmuka", "perancangan antarmuka", "evaluasi antarmuka", "evaluasi pengalaman pengguna", "desain pengalaman pengguna", "perancangan ui ux", "pengujian usability", "usability testing", "user interface design", "user experience evaluation", "human-centered design", "design thinking", "heuristic evaluation", "heuristic evaluation", "system usability scale", "sus", "ueq", "user experience questionnaire")
]


def _ada(teks: str, istilah: str) -> bool:
    return re.search(r"(?<![a-z0-9])" + re.escape(istilah) + r"(?![a-z0-9])", teks) is not None


def perluas(query: str) -> tuple[str, list[str]]:
    """Kembalikan (query yang sudah diperluas, daftar istilah yang ditambahkan)."""
    q = " " + re.sub(r"\s+", " ", query.lower()) + " "
    tambahan = []
    for kel in KELOMPOK:
        pemicu = [t.lstrip("-") for t in kel]
        if any(_ada(q, t) for t in pemicu):
            tambahan += [t for t in kel if not t.startswith("-") and not _ada(q, t) and t not in tambahan]
    return (query + " " + " ".join(tambahan)).strip(), tambahan
