import os

import streamlit as st

from web.config import DATA_PATH
from web.data import load_data
from web.halaman import (
    benchmark_page,
    compare_page,
    explore_page,
    home_page,
    search_page,
    theory_page,
)
from web.theme import inject_css

SIDEBAR_BRAND = """
<div class="sidebar-brand">
    <span class="sidebar-kicker">Tugas Besar AKA</span>
    <span class="sidebar-title">LCS pada Judul Berita</span>
    <span class="sidebar-sub">Kelompok Kebangkitan, IF-49-11</span>
</div>
"""

SIDEBAR_FOOTER = """
<div class="sidebar-foot">
    Algoritma: LCS Iteratif vs Rekursif<br>
    Dataset: Indonesian News Title<br>
    90.891 judul, 9 kategori
</div>
"""


def main() -> None:
    st.set_page_config(
        page_title="LCS Judul Berita - AKA Kebangkitan",
        layout="wide",
    )
    inject_css()
    if not os.path.exists(DATA_PATH):
        st.error(
            f"Dataset tidak ditemukan di `{DATA_PATH}`. Unduh Indonesian News Title Dataset "
            "dari Kaggle, lalu letakkan `indonesian-news-title.csv` di folder `notebook/`."
        )
        st.stop()

    df = load_data(DATA_PATH)

    st.sidebar.markdown(SIDEBAR_BRAND, unsafe_allow_html=True)
    pages = {
        "Beranda": lambda: home_page.render(df),
        "Bandingkan Dua Judul": lambda: compare_page.render(df),
        "Cari Judul Mirip": lambda: search_page.render(df),
        "Benchmark & Grafik": lambda: benchmark_page.render(df),
        "Teori Kompleksitas": theory_page.render,
        "Eksplorasi Dataset": lambda: explore_page.render(df),
    }
    choice = st.sidebar.radio(
        "Navigasi", list(pages.keys()), label_visibility="collapsed"
    )
    st.sidebar.markdown(SIDEBAR_FOOTER, unsafe_allow_html=True)
    pages[choice]()


if __name__ == "__main__":
    main()
