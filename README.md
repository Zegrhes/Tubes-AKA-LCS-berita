# Tubes AKA - LCS Judul Berita (Kelompok OAS)

Aplikasi Streamlit untuk membandingkan algoritma **Longest Common Subsequence (LCS) iteratif dan rekursif** pada judul berita Indonesia.

## Menjalankan di Lokal

1. Clone repositori:

```powershell
git clone https://github.com/Zegrhes/Tubes-AKA-LCS-berita.git
cd Tubes-AKA-LCS-berita
```

2. Unduh **Indonesian News Title Dataset** dari Kaggle:

   https://www.kaggle.com/datasets/ibamibrahim/indonesian-news-title

   Letakkan file CSV hasil unduhan di root proyek dengan nama `indonesian-news-title.csv`. Dataset tidak disertakan di repositori karena berukuran 16 MB dan mengikuti lisensi sumbernya.

3. Pasang dependensi lalu jalankan:

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

Browser akan terbuka di `http://localhost:8501`. Untuk menjalankan tanpa membuka browser:

```powershell
streamlit run app.py --server.headless true --server.port 8501
```

## Struktur Repositori

```text
Tubes-AKA-LCS-berita/
├── app.py                         # Entry point: konfigurasi halaman dan navigasi sidebar
├── lcs_core.py                    # Algoritma LCS murni (tanpa Streamlit)
├── lcs_app/
│   ├── config.py                  # Path, nama algoritma, batas, palet warna
│   ├── theme.py                   # Inject CSS, header halaman, gaya grafik
│   ├── data.py                    # load_data (cache), simpan CSV, parsing ukuran
│   ├── components.py              # Komponen pemilih judul dari dataset
│   ├── charts.py                  # Semua pembuat grafik Matplotlib
│   ├── search.py                  # Pencarian judul mirip + checkpoint waktu
│   ├── benchmark.py               # Benchmark panjang string dan pemindaian
│   ├── empirical.py               # Regresi log-log dan perbandingan empiris vs teori
│   └── pages/
│       ├── home_page.py           # Beranda
│       ├── compare_page.py        # Bandingkan Dua Judul
│       ├── search_page.py         # Cari Judul Mirip
│       ├── benchmark_page.py      # Benchmark & Grafik
│       ├── theory_page.py         # Teori Kompleksitas
│       └── explore_page.py        # Eksplorasi Dataset
├── assets/
│   └── style.css                  # Tema editorial kertas dan tinta
├── analisis_lcs_berita.ipynb      # Eksperimen dan analisis notebook
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml                # Tema Streamlit
```

### Alur Baca Kode

1. `app.py`: mengatur halaman, sidebar, dan memanggil `render(df)` halaman terpilih.
2. `lcs_core.py`: seluruh logika LCS (tokenisasi, iteratif, rekursif naif, rekursif + memo, similarity). Modul ini tidak bergantung pada Streamlit sehingga mudah diuji.
3. `lcs_app/config.py`: tempat mengubah batas algoritma, nama algoritma, dan palet warna.
4. `lcs_app/charts.py`: semua grafik dikumpulkan di satu berkas.
5. `lcs_app/pages/*.py`: setiap halaman hanya mengurus tampilan dan memanggil fungsi dari modul lain.

## File yang Tidak Di-commit

Daftar lengkap ada di `.gitignore`. File berikut hanya tersedia lokal:

- `indonesian-news-title.csv`: dataset yang diunduh terpisah dari Kaggle
- `docs/`: dokumen tugas dan panduan lokal
- `results/`: output yang dihasilkan aplikasi dan notebook, termasuk `benchmark_panjang.csv`, `benchmark_scan.csv`, dan `lcs_results.json`
- `__pycache__/`, `.ruff_cache/`, `.venv/`

Tanpa `results/lcs_results.json`, halaman **Eksplorasi Dataset** tetap berjalan dan menampilkan petunjuk untuk menjalankan notebook.

## Halaman Aplikasi

1. **Beranda**: ringkasan dataset, alur demo, dan pemetaan ketentuan tugas.
2. **Bandingkan Dua Judul**: pilih dua judul, centang algoritma, lalu tekan **Mulai Perbandingan**. Hasil LCS, waktu, dan tabel DP dipisah ke tab **Running Time** dan **Tabel DP & Subsequence**.
3. **Cari Judul Mirip**: pilih judul acuan, tentukan batas dan algoritma, lalu tekan **Mulai Pencarian**. Hasil mencakup perbandingan waktu, grafik time lapse, uji empiris terhadap teori, tabel hasil, dan unduh CSV.
4. **Benchmark & Grafik**: input size berupa panjang token judul atau jumlah judul dipindai, dengan pemilih skala Linear, Log, atau Log-Log + teori. Benchmark dijalankan lewat tombol **Jalankan Benchmark Panjang** atau **Jalankan Benchmark Pemindaian**, lalu disertai tabel uji empiris yang membandingkan eksponen regresi log-log dengan prediksi O/Θ/Ω.
5. **Teori Kompleksitas**: tabel kelas kompleksitas, grafik Big-O / Θ / Ω, heatmap kunjungan state DP, dan grafik pertumbuhan panggilan fungsi rekursif naif vs rekursif + memo.
6. **Eksplorasi Dataset**: distribusi data dan hasil eksperimen notebook.

Tema antarmuka memakai mode terang editorial (latar kertas, tinta gelap, aksen teal) yang diatur di `.streamlit/config.toml` dan `assets/style.css`. Warna grafik mengikuti `lcs_app/config.py`.

## Catatan Rekursif Naif

Rekursif naif memiliki kompleksitas eksponensial `O(2^(n+m))`, sehingga dibatasi:

- Halaman perbandingan: 3.000.000 panggilan fungsi.
- Pencarian judul: maksimal 100 judul, 500.000 panggilan per pasangan.
- Benchmark panjang: panjang ≤ 11 token, 4.000.000 panggilan.

Untuk data besar, gunakan **Iteratif** atau **Rekursif + Memoization**.
