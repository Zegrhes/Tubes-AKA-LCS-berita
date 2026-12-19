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

1. **Running Time** (halaman pertama): pilih algoritma, kasus, dan ukuran input, lalu tekan **Jalankan pengujian**. Hasilnya berupa waktu tiap algoritma, grafik, tabel, dan unduhan CSV. Contoh untuk 2 sampai 12 kata sudah terisi saat halaman dibuka.
2. **Bandingkan Judul**: pilih dua judul dari dataset untuk melihat skor kemiripan, kata yang sama, waktu tiap algoritma, dan tabel LCS.
3. **Cari Judul Mirip**: pilih judul acuan, algoritma, dan jumlah judul yang dipindai.
4. **Teori**: tabel kompleksitas, relasi rekurensi, dan kode ketiga algoritma.

Tema diatur di `.streamlit/config.toml` dan `web/assets/style.css`.

## Batas Versi Rekursif

Rekursif tanpa memoisasi tumbuh eksponensial, sehingga dihentikan setelah 6.000.000 panggilan dan pencarian judulnya dibatasi 100 judul.
