# Tubes AKA — LCS Judul Berita (Kelompok OAS)

Aplikasi demo Streamlit untuk membandingkan algoritma **Longest Common Subsequence (LCS) iteratif vs rekursif** pada judul berita Indonesia.

## Menjalankan di Lokal

1. Clone repositori:

```powershell
git clone https://github.com/Zegrhes/Tubes-AKA-LCS-berita.git
cd Tubes-AKA-LCS-berita
```

2. Unduh dataset **Indonesian News Title Dataset** dari Kaggle:

   https://www.kaggle.com/datasets/ibamibrahim/indonesian-news-title

   Letakkan file CSV hasil unduhan di root proyek dengan nama:

   ```text
   indonesian-news-title.csv
   ```

   Dataset tidak disertakan di repositori karena berukuran 16 MB dan mengikuti lisensi sumbernya.

3. Pasang dependensi dan jalankan:

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

Browser akan terbuka di `http://localhost:8501`.

Jika server dijalankan tanpa membuka browser:

```powershell
streamlit run app.py --server.headless true --server.port 8501
```

## Struktur Repositori

```text
Tubes-AKA-LCS-berita/
├── app.py                         # Entry point: konfigurasi halaman + navigasi sidebar
├── lcs_core.py                    # Algoritma LCS murni (tanpa Streamlit)
├── lcs_app/
│   ├── config.py                  # Path, nama algoritma, batas, palet warna
│   ├── theme.py                   # Inject CSS, header halaman, gaya grafik
│   ├── data.py                    # load_data (cache), simpan CSV, parsing ukuran
│   ├── components.py              # Komponen pemilih judul dari dataset
│   ├── charts.py                  # Semua pembuat grafik Matplotlib
│   ├── search.py                  # Mesin pencarian judul mirip + checkpoint waktu
│   ├── benchmark.py               # Benchmark panjang string & pemindaian
│   └── pages/
│       ├── home_page.py           # Halaman Beranda
│       ├── compare_page.py        # Halaman Bandingkan Dua Judul
│       ├── search_page.py         # Halaman Cari Judul Mirip
│       ├── benchmark_page.py      # Halaman Benchmark & Grafik
│       ├── theory_page.py         # Halaman Teori Kompleksitas
│       └── explore_page.py        # Halaman Eksplorasi Dataset
├── assets/
│   └── style.css                  # Tema editorial (kertas, tinta, teal)
├── analisis_lcs_berita.ipynb      # Eksperimen & analisis notebook
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml                # Tema Streamlit
```

### Alur Baca Kode

1. Mulai dari `app.py` — hanya mengatur halaman, sidebar, dan memanggil `render(df)` halaman terpilih.
2. `lcs_core.py` — semua logika LCS: tokenisasi, iteratif, rekursif naif, rekursif + memo, similarity. Tidak bergantung pada Streamlit sehingga mudah diuji.
3. `lcs_app/config.py` — ubah batas algoritma, nama algoritma, atau palet di sini.
4. `lcs_app/charts.py` — semua grafik dikumpulkan di satu berkas.
5. `lcs_app/pages/*.py` — tiap halaman hanya mengurus tampilan dan memanggil fungsi dari modul lain.

## File yang Tidak Di-commit

Lihat `.gitignore`. File berikut hanya ada di lokal:

- `indonesian-news-title.csv` — dataset diunduh terpisah dari Kaggle
- `docs/` — dokumen tugas dan panduan lokal
- `results/` — semua output yang dihasilkan (benchmark CSV, `lcs_results.json`); `results/lcs_results.json` dibuat dengan menjalankan notebook `analisis_lcs_berita.ipynb`
- `__pycache__/`, `.ruff_cache/`, `.venv/`

Tanpa `results/lcs_results.json`, halaman **Eksplorasi Dataset** tetap berjalan dan menampilkan petunjuk untuk menjalankan notebook.

## Halaman Demo

1. **Beranda** — ringkasan dataset, alur demo, dan peta ketentuan aplikasi.
2. **Bandingkan Dua Judul** — bandingkan LCS iteratif, rekursif naif, dan rekursif + memoization sekaligus; hasil dipisah dalam tab **Running Time** (tabel + grafik dot-log) dan **Tabel DP & Subsequence**.
3. **Cari Judul Mirip** — checkbox untuk tiap algoritma (bisa lebih dari satu), mode Top-N atau Threshold, batas judul dipindai, grafik time lapse, tabel hasil dengan bar similarity, dan unduh CSV.
4. **Benchmark & Grafik** — input size berupa panjang token judul atau jumlah judul dipindai; tabel running time + pemilih skala grafik (Linear / Log / Log-Log + teori).
5. **Teori Kompleksitas** — tabel kelas kompleksitas ringkas dan grafik Big-O / Θ / Ω.
6. **Eksplorasi Dataset** — distribusi data dan hasil eksperimen notebook.

Tema antarmuka memakai mode gelap editorial (latar hijau-arang, teks krem, aksen teal/amber) yang diatur di `.streamlit/config.toml` dan `assets/style.css`; warna grafik mengikuti `lcs_app/config.py`.

## Catatan Rekursif Naif

Rekursif naif memiliki kompleksitas eksponensial `O(2^(n+m))`, sehingga dibatasi:

- Halaman perbandingan: batas 3.000.000 panggilan fungsi.
- Pencarian judul: maksimal 100 judul, maksimal 500.000 panggilan per pasangan.
- Benchmark panjang: hanya panjang ≤ 11 token dengan batas 4.000.000 panggilan.

Untuk data besar, gunakan **Iteratif** atau **Rekursif + Memoization**.
