# Tubes AKA - LCS Judul Berita (Kelompok Kebangkitan)

Aplikasi Streamlit untuk membandingkan algoritma **Longest Common Subsequence (LCS) iteratif dan rekursif** pada judul berita Indonesia.

## Menjalankan di Lokal

1. Clone repositori:

```powershell
git clone https://github.com/Zegrhes/Tubes-AKA-LCS-berita.git
cd Tubes-AKA-LCS-berita
```

2. Dataset `indonesian-news-title.csv` (16 MB) sudah ada di folder `notebook/`. Sumbernya **Indonesian News Title Dataset** dari Kaggle:

   https://www.kaggle.com/datasets/ibamibrahim/indonesian-news-title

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
app.py        Titik masuk aplikasi (streamlit run app.py)
algoritma/    LCS iteratif dan rekursif (lcs.py)
web/          Seluruh kode tampilan dan pengujian di aplikasi
notebook/     analisis.ipynb, dataset, dan grafik/ hasil notebook
```

## Halaman Aplikasi

1. **Beranda**: ringkasan dataset, alur demo, dan pemetaan ketentuan tugas.
2. **Bandingkan Dua Judul**: pilih dua judul, centang algoritma, lalu tekan **Mulai Perbandingan**. Hasil LCS, waktu, dan tabel DP dipisah ke tab **Running Time** dan **Tabel DP & Subsequence**.
3. **Cari Judul Mirip**: pilih judul acuan, tentukan batas dan algoritma, lalu tekan **Mulai Pencarian**. Hasil mencakup perbandingan waktu, grafik time lapse, uji empiris terhadap teori, tabel hasil, dan unduh CSV.
4. **Benchmark & Grafik**: input size berupa panjang token judul atau jumlah judul dipindai, dengan pemilih skala Linear, Log, atau Log-Log + teori. Benchmark dijalankan lewat tombol **Jalankan Benchmark Panjang** atau **Jalankan Benchmark Pemindaian**, lalu disertai tabel uji empiris yang membandingkan eksponen regresi log-log dengan prediksi O/Θ/Ω.
5. **Teori Kompleksitas**: tabel kelas kompleksitas, grafik Big-O / Θ / Ω, heatmap kunjungan state DP, dan grafik pertumbuhan panggilan fungsi naive recursion vs rekursif dengan memoisasi.
6. **Eksplorasi Dataset**: distribusi data dan hasil eksperimen notebook.

Tema antarmuka memakai mode terang editorial (latar kertas, tinta gelap, aksen teal) yang diatur di `.streamlit/config.toml` dan `web/assets/style.css`. Warna grafik mengikuti `web/config.py`.

## Catatan Naive Recursion

Naive recursion memiliki kompleksitas eksponensial `O(2^(n+m))`, sehingga dibatasi:

- Halaman perbandingan: 3.000.000 panggilan fungsi.
- Pencarian judul: maksimal 100 judul, 500.000 panggilan per pasangan.
- Benchmark panjang: panjang ≤ 11 token, 4.000.000 panggilan.

Untuk data besar, gunakan **Iteratif** atau **Rekursif dengan memoisasi**.
