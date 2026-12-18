import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from lcs_app.config import PALETTE
from lcs_app.theme import page_header, style_axes

TASK_MAPPING = [
    ("Antarmuka utama", "Beranda dengan ringkasan dataset dan navigasi sidebar"),
    (
        "Pilihan iteratif / rekursif",
        "Checkbox algoritma di halaman Bandingkan Dua Judul, Cari Judul Mirip, dan Benchmark",
    ),
    (
        "Penentuan input size",
        "Panjang token, jumlah Top-N, batas judul dipindai, dan daftar ukuran benchmark",
    ),
    (
        "Tabel running time",
        "Tabel waktu iteratif vs rekursif di halaman Bandingkan, Cari Judul Mirip, dan Benchmark",
    ),
    (
        "Grafik running time",
        "Grafik linear, log, dan log-log dengan garis teori pada halaman Benchmark",
    ),
]


def _render_category_chart(df: pd.DataFrame) -> None:
    counts = df["category"].value_counts().sort_values()
    fig, ax = plt.subplots(figsize=(7, 3.8), facecolor=PALETTE["background"])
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
    style_axes(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


def render(df: pd.DataFrame) -> None:
    page_header(
        "Mengukur Kemiripan Judul Berita dengan LCS",
        "Membandingkan algoritma Longest Common Subsequence (LCS) iteratif dan rekursif "
        "pada judul berita Indonesia.",
    )
    st.markdown(
        '<div class="byline">Kelompok OAS · IF-49-11 · Alfandi Hassan (10125053) · '
        "Muhammad Rakan Arami (1012500393) · Syahran Fadhil Dafanindra (1012500120)</div>",
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jumlah judul", f"{len(df):,}")
    c2.metric("Jumlah kategori", f"{df['category'].nunique()}")
    c3.metric("Rata-rata token/judul", f"{df['token_count'].mean():.1f}")
    c4.metric("Judul terpanjang (token)", f"{df['token_count'].max()}")

    col_left, col_right = st.columns([1.15, 1])
    with col_left:
        st.subheader("Distribusi kategori")
        _render_category_chart(df)

    with col_right:
        st.subheader("Alur demo")
        st.markdown(
            """
            1. **Bandingkan Dua Judul**: pilih dua judul, jalankan tiga algoritma, lihat tabel DP dan waktu.
            2. **Cari Judul Mirip**: pilih acuan, centang algoritma, cari Top-N atau threshold.
            3. **Benchmark & Grafik**: atur ukuran masukan, pilih skala, lihat tabel dan grafik.
            4. **Teori Kompleksitas**: definisi Big-O, Θ, Ω dan posisi ketiga algoritma.
            5. **Eksplorasi Dataset**: distribusi data serta hasil eksperimen notebook.
            """
        )
        st.caption(
            "Preprocessing: huruf kecil, tanda baca dibuang, lalu dipecah menjadi token kata. "
            "Similarity = LCS / max(panjang token judul 1, panjang token judul 2)."
        )

    st.subheader("Ketentuan tugas dan implementasi")
    mapping = pd.DataFrame(TASK_MAPPING, columns=["Ketentuan", "Di aplikasi"])
    st.dataframe(mapping, hide_index=True)
