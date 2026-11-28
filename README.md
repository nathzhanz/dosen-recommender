# Rekomendasi Calon Dosen Pembimbing (Topik 4)

Tugas Project **Temu Kembali Informasi**, Prodi Sistem dan Teknologi Informasi, Universitas Negeri Jakarta (UNJ).

Sistem menerima ide judul/topik skripsi lalu merangking dosen yang paling sesuai, lengkap dengan skor,
penjelasan (kata kunci yang cocok dan judul pendukung), serta beban bimbingan dosen.

## Anggota dan pembagian tugas
| Anggota | Peran | Bagian utama |
|---|---|---|
| Muhammad Naufal Athallah | Data engineer & pre-processing | Pengumpulan data, anonimisasi, `src/preprocess.py`, `data_collection/` |
| Naufal Hibatullah Thariq | Core IR developer | `src/index.py`, `src/ranking.py`, `src/recommender.py` |
| Naila Shabrina | Evaluation & testing | Query uji + penilaian relevansi, `src/evaluate.py`, failure analysis |
| Muhammad Naufal Razan | Full-stack & integrasi | `app.py`, README, integrasi repo, video demo, laporan akhir |

Setiap anggota wajib memahami dan mampu menjelaskan seluruh kode.

## Fitur
- Inverted index buatan sendiri (tanpa library pencarian siap pakai).
- Dua model ranking: **TF-IDF (cosine)** dan **BM25** (k1=1.5, b=0.75).
- Tiga representasi profil dosen: **publikasi saja**, **gabungan** (publikasi + judul skripsi yang dibimbing), dan **gabungan + keahlian** (ditambah bidang keahlian dan rumpun KBI dari data dosen).
- **Pencarian dengan kata kunci**: tab "Pilih topik" (topik diambil dari bidang keahlian dosen) dan **perluasan sinonim Indonesia-Inggris** (`src/expand.py`), sehingga query tidak harus sama dengan judul skripsi.
- Kartu dosen menampilkan **prodi, rumpun KBI, bidang keahlian** (yang cocok diberi warna), beban bimbingan, dan tautan ke pencarian pegawai satudata UNJ.
- Filter prodi dan rumpun KBI; antarmuka ramah HP; siap di-deploy sebagai web publik (`DEPLOY.md`).
- Penjelasan rekomendasi: kata kunci yang cocok dan judul pendukung.
- Bonus: **pertimbangan beban bimbingan** (slider; skripsi dibimbing dibanding kuota) dan **tampilan perbandingan berdampingan** profil publikasi vs gabungan.

## Struktur repo
| Komponen | File |
|---|---|
| Pre-processing (normalisasi, tokenisasi, stopword, stemming Sastrawi) | `src/preprocess.py` |
| Inverted index (postings, df, panjang dokumen) | `src/index.py` |
| Model ranking TF-IDF dan BM25 | `src/ranking.py` |
| Profil dosen, ranking, penjelasan, beban bimbingan | `src/recommender.py` |
| Perluasan query (sinonim ID-EN) | `src/expand.py` |
| Evaluasi hold-out (Success@1, Success@3, MRR) dan ablasi fitur | `src/evaluate.py` (`--ablasi`) |
| Grafik evaluasi | `src/plot_evaluasi.py` |
| Antarmuka web | `app.py` (Streamlit) |
| Pengumpulan dan penggabungan data | `data_collection/` |
| Data siap pakai | `data/` |
| Query uji dan hasil evaluasi | `eval/` |

## Tampilan
Aplikasi web dibangun dengan Streamlit dan bisa dipakai di desktop maupun
perangkat mobile. Tampilan dibagi menjadi dua tab input, panel pengaturan,
dan kartu hasil per dosen.

### 1. Input ide judul

Pengguna menulis ide judul atau topik skripsi dalam kalimat bebas. Tersedia
lima contoh siap klik (Sentimen media sosial, UI/UX aplikasi, Jaringan &
keamanan, Prediksi penyakit, E-modul interaktif) yang mengisi kolom teks
secara otomatis.

<table>
  <tr>
    <th>Desktop</th>
    <th>Mobile</th>
  </tr>
  <tr>
    <td><img src="docs/d_ide_judul.png" width="560" alt="Tab ide judul di desktop"></td>
    <td><img src="docs/m_ide_judul.jpg" width="220" alt="Tab ide judul di mobile"></td>
  </tr>
</table>

### 2. Input pilih topik

Alternatif bagi pengguna yang belum punya judul. Satu atau beberapa topik
dipilih dari daftar, tanpa perlu menulis kalimat lengkap.

<table>
  <tr>
    <th>Desktop</th>
    <th>Mobile</th>
  </tr>
  <tr>
    <td><img src="docs/d_pilih_topik.png" width="560" alt="Tab pilih topik di desktop"></td>
    <td><img src="docs/m_pilih_topik.jpg" width="220" alt="Tab pilih topik di mobile"></td>
  </tr>
</table>

### 3. Pengaturan pencarian

Panel yang dapat dibuka-tutup berisi parameter pencarian: model ranking
(BM25 atau TF-IDF), jenis profil dosen, perluasan sinonim Indonesia-Inggris,
jumlah dosen yang ditampilkan, bobot pertimbangan beban bimbingan, filter
prodi, filter rumpun KBI, dan opsi membandingkan dua profil berdampingan.

<table>
  <tr>
    <th>Desktop</th>
    <th>Mobile</th>
  </tr>
  <tr>
    <td><img src="docs/d_pengaturan.png" width="560" alt="Pengaturan pencarian di desktop"></td>
    <td><img src="docs/m_pengaturan.jpg" width="220" alt="Pengaturan pencarian di mobile"></td>
  </tr>
</table>

### 4. Hasil rekomendasi

Setiap dosen ditampilkan sebagai satu kartu berperingkat yang memuat
penjelasan mengapa dosen tersebut direkomendasikan.

<table>
  <tr>
    <th>Desktop</th>
    <th>Mobile</th>
  </tr>
  <tr>
    <td><img src="docs/d_dosen.png" width="460" alt="Kartu hasil dosen di desktop"></td>
    <td><img src="docs/m_dosen.jpg" width="220" alt="Kartu hasil dosen di mobile"></td>
  </tr>
</table>

## Cara menjalankan
Butuh Python 3.10+ .
```bash
pip install -r requirements.txt
streamlit run app.py          # buka http://localhost:8501 (untuk web publik: lihat DEPLOY.md)
python -m src.evaluate        # hasil di folder eval/
```
Aplikasi terbuka di `http://localhost:8501`. Versi yang sudah di-deploy
tersedia di https://rekomendasi-pembimbing-unj.streamlit.app

### Cara memakai

1. **Masukkan topik.** Pilih tab *Ide judul / kalimat* untuk menulis ide judul
   atau topik, atau tab *Pilih topik* untuk memilih dari daftar. Klik
   **Cari dosen**.
2. **Pengaturan (opsional).** Buka *Pengaturan pencarian* untuk mengubah
   model ranking, jenis profil dosen, jumlah dosen yang ditampilkan, serta
   filter prodi dan rumpun KBI. Nilai awalnya BM25, profil
   *Publikasi + skripsi + keahlian*, dan 3 dosen.
3. **Pemrosesan query.** Teks dinormalisasi, dipecah menjadi token, dibuang
   stopword-nya, lalu di-stem. Bila opsi *Perluas dengan sinonim
   Indonesia-Inggris* aktif, query ditambah padanan istilahnya. Contoh pada
   topik jaringan: *computer network*, *network security*, *cybersecurity*,
   *keamanan siber*, dan *cyber security*. Daftar sinonim yang dipakai
   ditampilkan di atas hasil.
4. **Pencarian dan ranking.** Query dicocokkan dengan inverted index yang
   dibangun dari profil tiap dosen (satu dokumen per dosen), lalu dosen
   diurutkan memakai BM25 atau TF-IDF sesuai pilihan. Judul di header hasil
   menunjukkan konfigurasi yang dipakai, misalnya *Hasil (BM25, publikasi +
   skripsi + keahlian)*.
5. **Pertimbangan beban bimbingan.** Slider *Pertimbangan beban bimbingan*
   mengatur seberapa besar beban memengaruhi urutan. Pada nilai 0.00,
   peringkat murni berdasarkan kecocokan topik.
6. **Membaca kartu hasil.** Tiap kartu memuat:
   - **Peringkat, nama dosen, dan prodi.**
   - **Kecocokan:** skor model, beserta persentase relatif terhadap dosen
     dengan skor tertinggi (dosen peringkat 1 selalu 100%).
   - **Beban bimbingan:** jumlah skripsi yang pernah dibimbing dibanding
     kuota dosen, misalnya 90/20 (melebihi kuota). Beban dihitung dari jumlah skripsi yang tercatat di
     repositori, sehingga menggambarkan riwayat bimbingan dan belum tentu
     beban saat ini.
   - **Rumpun KBI** dan **bidang keahlian**. Bidang keahlian berwarna hijau
     berarti cocok dengan pencarian.
   - **Kata kunci yang cocok** (dalam bentuk dasar hasil stemming), yaitu
     kata yang paling berkontribusi pada skor.
   - **Judul pendukung:** judul skripsi bimbingan, publikasi, dan bidang
     keahlian dari profil dosen yang menjadi dasar kecocokan.
   - Tombol **Cari profil di satudata UNJ** untuk melihat profil resmi dosen.
7. **Membandingkan profil.** Centang *Bandingkan dua profil berdampingan*
   untuk melihat perbedaan hasil antar jenis profil dosen pada query yang
   sama.

## Data
| Berkas | Isi | Kolom |
|---|---|---|
| `data/lecturers.csv` | 24 dosen pembimbing | `id, nama, bidang, kuota, pakar, rumpun_kbi` |
| `data/publications.csv` | 328 judul publikasi dosen | `lecturer_id, judul, tahun` |
| `data/theses.csv` | 592 baris skripsi-pembimbing (310 skripsi) | `thesis_id, judul, lecturer_id, tahun` |

**Sumber (informasi publik):**
- Skripsi dan nama pembimbing: Repositori UNJ (repository.unj.ac.id), program studi S1 Sistem dan Teknologi Informasi dan S1 PTIK.
- Publikasi dosen: Scopus, Google Scholar, Garuda (garuda.kemdiktisaintek.go.id), dan SINTA (sinta.kemdiktisaintek.go.id). Data publikasi diperbarui **19-20 November 2026**: judul di luar keilmuan komputer dibuang manual, judul ganda per dosen dihapus, dan satu dosen (Rauhil Fahmi, belum punya skripsi di repositori, beban 0) ditambahkan. Berkas sumber: `data_collection/out/Dataset_Publikasi_Dosen.xlsx` (satu sheet per dosen, 24 dosen); diubah menjadi CSV dengan `python data_collection/import_dataset_xlsx.py`, lalu `python data_collection/build_dataset.py`.
- Tanggal pengambilan: **11-12 November 2026**.

**Etika dan privasi:** nama mahasiswa dan NIM **tidak** disimpan. Data hanya memuat judul skripsi, tahun, dan nama dosen (informasi publik).
Pengambilan data dari repositori memakai jeda antar-permintaan dan mengikuti robots.txt. Cara membuat ulang data: `data_collection/README.md`.
Periksa data dengan `python data_collection/check_data.py`.

**Catatan penting data:**
- **Kuota**, **bidang keahlian** (`pakar`), dan **rumpun KBI** berasal dari berkas `dosen.csv` (`data_collection/out/dosen.csv`), diubah menjadi `lecturers_info.csv` dan digabung oleh `build_dataset.py`. Kuota semua dosen di berkas itu bernilai 20.
- Semua 24 dosen punya publikasi (Rauhil Fahmi belum punya skripsi, bebannya 0). Beberapa dosen publikasinya sedikit (mis. Vannisa Irma Dewi dan Via Tuhamah Fauziastuti masing-masing satu judul), sehingga profilnya lemah.
- Sebagian judul publikasi berbahasa Inggris sedangkan query berbahasa Indonesia; kata yang sama tidak otomatis cocok.

## Evaluasi
Metode: judul skripsi lama dijadikan query; hasil **benar** bila salah satu pembimbing asli muncul di 3 besar.
Skripsi uji **dikeluarkan dari profil dosen** (hold-out) agar tidak terjadi kebocoran.
Query: **30 judul** yang disusun dan dinilai secara manual (`eval/query_uji_manual.csv`), termasuk **5 baris dinilai penilai di luar kelompok**.

| Profil | Model | Success@1 | Success@3 | MRR |
|---|---|---|---|---|
| publikasi | TF-IDF | 0.100 | 0.400 | 0.314 |
| publikasi | BM25 | 0.133 | 0.433 | 0.330 |
| gabungan | TF-IDF | 0.200 | 0.400 | 0.402 |
| gabungan | BM25 | **0.333** | **0.467** | **0.481** |

Profil gabungan dengan BM25 paling baik. Hasil lengkap: `eval/hasil_evaluasi.csv`; query yang gagal: `eval/query_gagal.json`.

**Fitur pencarian kata kunci (ablasi, BM25, 30 query yang sama):**

| Konfigurasi | Success@1 | Success@3 | MRR |
|---|---|---|---|
| gabungan (acuan) | 0.333 | 0.467 | 0.481 |
| gabungan + sinonim | 0.333 | 0.567 | 0.499 |
| gabungan + keahlian | 0.333 | 0.500 | 0.487 |
| gabungan + keahlian + sinonim | 0.267 | 0.633 | 0.465 |

Kedua fitur menaikkan Success@3 tanpa merusak hasil, tetapi satu query setara 3,3 poin dan query uji berupa judul lengkap, bukan kata kunci pendek, jadi tabel ini terutama bukti bahwa fitur baru tidak merugikan. Hasil lengkap: `python -m src.evaluate --ablasi` -> `eval/hasil_ablasi.csv`.

## Keterbatasan
- Dataset kecil (24 dosen); hasil evaluasi belum mewakili seluruh dosen.
- Dosen dengan profil besar cenderung mendominasi karena cocok pada kata umum.
- Kamus sinonim Indonesia-Inggris (`src/expand.py`) kecil dan ditulis tangan; istilah di luar kamus tidak diperluas.
- Kuota bimbingan sama (20) untuk semua dosen sesuai `dosen.csv`; beban dihitung dari skripsi yang ada di repositori, bukan jumlah bimbingan aktif.
- Kata kunci pada penjelasan rekomendasi selalu dihitung dari kontribusi BM25, walaupun pengguna memilih TF-IDF, sehingga bisa sedikit berbeda dari alasan ranking TF-IDF.
- Dosen dengan profil sangat kecil (mis. satu publikasi) bisa naik ke peringkat atas bila kata query kebetulan cocok.

## Penggunaan alat AI
Kelompok menggunakan Claude (Anthropic) untuk membantu pengerjaan proyek baik struktur kode maupun query, serta menulis skrip pengumpulan data. Seluruh keluaran AI ditinjau, diuji, dan disesuaikan oleh anggota kelompok. Setiap anggota akan tetap memahami dan wajib bisa menjelaskan seluruh kode dan hasil saat presentasi.

Data skripsi dikumpulkan dari halaman publik repositori UNJ untuk prodi Sistem dan Teknologi Informasi dan Pendidikan Teknik Informatika dan Komputer, periode 2024-2026 menggunakan script python lewat google collab. Pengambilan data mematuhi robots.txt situs bersangkutan, dengan jeda 1,5 detik antar permintaan agar tidak memberatkan server. Data yang disimpan hanya judul, tahun, dan nama dosen pembimbing. Data mahasiswa tidak disimpan maupun ditampilkan. Nama dosen pembimbing merupakan informasi publik yang tercantum di repositori. Sumber dan tanggal pengambilan data dicatat dalam README. Untuk data publikasi dosen diambil secara manual dari Google Scholar, Garuda, dan SINTA.

## Hasil Evaluasi

Evaluasi memakai 30 query uji berupa judul skripsi lama. Satu query dianggap
berhasil bila salah satu pembimbing aslinya muncul di peringkat yang dihitung.
Skripsi uji dikeluarkan dari profil dosen agar tidak terjadi kebocoran data.
Empat konfigurasi dibandingkan: dua representasi profil (publikasi saja dan
gabungan publikasi + skripsi bimbingan) dengan dua model ranking (TF-IDF dan BM25).

![Perbandingan Success@1, Success@3, dan MRR per konfigurasi](eval/Grafik_Evaluasi.jpg)

| Konfigurasi        | Success@1 | Success@3 | MRR   |
|--------------------|-----------|-----------|-------|
| Publikasi + TF-IDF | 0,100 (3/30)  | 0,400 (12/30) | 0,314 |
| Publikasi + BM25   | 0,133 (4/30)  | 0,433 (13/30) | 0,330 |
| Gabungan + TF-IDF  | 0,200 (6/30)  | 0,400 (12/30) | 0,402 |
| Gabungan + BM25    | 0,333 (10/30) | 0,467 (14/30) | 0,481 |

### Temuan

1. **Profil gabungan lebih baik daripada profil publikasi saja** pada kedua
   model. Peningkatan paling jelas terlihat di Success@1 dan MRR. Pada BM25,
   Success@1 naik dari 0,133 ke 0,333 dan MRR dari 0,330 ke 0,481. Pada TF-IDF,
   Success@1 naik dari 0,100 ke 0,200 dan MRR dari 0,314 ke 0,402. Dugaan kami,
   judul skripsi yang pernah dibimbing memberi sinyal topik yang lebih dekat
   dengan ide judul mahasiswa daripada judul publikasi.
2. **BM25 sama atau lebih baik daripada TF-IDF** pada semua konfigurasi, dengan
   selisih terbesar pada profil gabungan (MRR 0,481 vs 0,402). Dugaan kami,
   normalisasi panjang dokumen dan saturasi frekuensi term pada BM25 membantu
   karena panjang profil antar dosen sangat berbeda. Dugaan ini belum diuji
   secara terpisah.
3. **Konfigurasi terbaik adalah Gabungan + BM25:** pembimbing asli berada di
   peringkat 1 pada 10 dari 30 query, di tiga besar pada 14 dari 30 query, dan
   rata-rata kebalikan peringkat (MRR) 0,481.
4. **Success@3 relatif berdekatan** (0,400 sampai 0,467), selisihnya hanya 1-2
   query. Dengan 30 query, selisih sekecil itu belum cukup untuk menyimpulkan
   bahwa satu model lebih unggul. Perbedaan yang lebih meyakinkan ada pada
   Success@1 dan MRR.
