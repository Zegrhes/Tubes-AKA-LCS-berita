import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from lcs_app.config import PALETTE
from lcs_app.theme import page_header, style_axes


def render(df: pd.DataFrame) -> None:
    page_header(
        "Tugas Besar Analisis Kompleksitas Algoritma · IF-49-11 · Kelompok OAS",
        "Mengukur Kemiripan Judul Berita dengan LCS",
        "Demo perbandingan algoritma Longest Common Subsequence (LCS) iteratif dan rekursif "
        "untuk mengukur kemiripan struktur kalimat antara dua judul berita Indonesia.",
    )
    st.markdown(
        '<div class="byline">Alfandi Hassan (10125053) · Muhammad Rakan Arami (1012500393) · '
        "Syahran Fadhil Dafanindra (1012500120)</div>",
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jumlah judul", f"{len(df):,}")
    c2.metric("Jumlah kategori", f"{df['category'].nunique()}")
    c3.metric("Rata-rata token/judul", f"{df['token_count'].mean():.1f}")
    c4.metric("Judul terpanjang (token)", f"{df['token_count'].max()}")

    st.markdown("---")
    col_left, col_right = st.columns([1.15, 1])
    with col_left:
        st.subheader("Distribusi kategori")
        counts = df["category"].value_counts().sort_values()
        fig, ax = plt.subplots(figsize=(7, 4), facecolor=PALETTE["background"])
        bars = ax.barh(counts.index, counts.values, color=PALETTE["teal"], height=0.6)
        ax.set_xlim(0, counts.max() * 1.16)
        for bar, value in zip(bars, counts.values):
            ax.text(
                value + counts.max() * 0.015,
                bar.get_y() + bar.get_height() / 2,
                f"{value:,}",
                va="center",
                fontsize=8,
                color=PALETTE["muted"],
            )
        ax.set_xlabel("Jumlah judul")
        ax.set_title("Jumlah judul berita per kategori", loc="left")
        style_axes(ax)
        ax.grid(axis="y", visible=False)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with col_right:
        st.subheader("Alur demo")
        st.markdown(
            """
            1. **Bandingkan Dua Judul** — pilih dua judul dari dataset, jalankan algoritma
               iteratif dan rekursif, lalu lihat tabel DP, subsequence LCS, similarity,
               serta perbandingan running time.
            2. **Cari Judul Mirip** — pilih satu judul acuan, cari Top-N atau berdasarkan
               threshold similarity, dengan batas jumlah judul yang dipindai.
            3. **Benchmark & Grafik** — atur ukuran masukan, lihat tabel running time
               iteratif vs rekursif dan grafik pertumbuhannya.
            4. **Teori Kompleksitas** — pelajari definisi Big-O, Θ, Ω dan posisi kelas
               kompleksitas kedua algoritma.
            5. **Eksplorasi Dataset** — lihat distribusi data dan hasil eksperimen notebook.
            """
        )
        st.caption(
            "Preprocessing: huruf kecil, tanda baca dibuang, judul dipecah menjadi token kata. "
            "Similarity = panjang LCS / max(panjang token judul 1, panjang token judul 2)."
        )

    st.markdown("---")
    st.subheader("Pemenuhan ketentuan aplikasi")
    req_df = pd.DataFrame(
        [
            {
                "Ketentuan": "Antarmuka utama",
                "Implementasi": "Halaman Beranda dengan ringkasan dataset dan navigasi sidebar",
            },
            {
                "Ketentuan": "User dapat memilih iteratif / rekursif",
                "Implementasi": "Pilihan algoritma di halaman Bandingkan Dua Judul, Cari Judul Mirip, dan Benchmark",
            },
            {
                "Ketentuan": "User dapat menentukan input size",
                "Implementasi": "Panjang token, jumlah Top-N, batas judul dipindai, dan daftar ukuran benchmark",
            },
            {
                "Ketentuan": "Tabel perbandingan running time",
                "Implementasi": "Tabel waktu iteratif vs rekursif di halaman Bandingkan, Pencarian, dan Benchmark",
            },
            {
                "Ketentuan": "Visualisasi grafik running time",
                "Implementasi": "Grafik linear, log, dan log-log dengan overlay kurva teori",
            },
        ]
    )
    st.dataframe(req_df, hide_index=True)
