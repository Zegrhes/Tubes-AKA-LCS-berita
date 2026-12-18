import os

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import lcs_core as lc
from lcs_app.benchmark import run_length_benchmark, run_scan_benchmark
from lcs_app.charts import make_length_chart, make_scan_chart
from lcs_app.components import title_picker
from lcs_app.config import (
    BENCH_LEN_PATH,
    BENCH_SCAN_PATH,
    NAIVE_BENCH_MAX_CALLS,
    NAIVE_BENCH_MAX_LEN,
)
from lcs_app.data import parse_sizes, save_csv
from lcs_app.empirical import analyze_length_scaling, analyze_scan_scaling
from lcs_app.theme import page_header

LENGTH_SCALES = {
    "Linear": "linear",
    "Log": "log",
    "Log-Log + Teori": "loglog",
}
SCAN_SCALES = {
    "Linear": "linear",
    "Log": "log",
    "Log-Log": "loglog",
}


def _load_benchmark(session_key: str, path: str):
    bench_df = st.session_state.get(session_key)
    if bench_df is not None:
        return bench_df, "sesi ini"
    if os.path.exists(path):
        return pd.read_csv(path), "file hasil tersimpan"
    return None, ""


def _download_benchmark_button(
    bench_df: pd.DataFrame, label: str, file_name: str, key: str
) -> None:
    st.download_button(
        label,
        data=bench_df.to_csv(index=False).encode("utf-8"),
        file_name=file_name,
        mime="text/csv",
        key=key,
    )


def _format_length_table(bench_df: pd.DataFrame) -> pd.DataFrame:
    display = bench_df.copy()
    display["Rekursif Naif (ms)"] = display["Rekursif Naif (ms)"].map(
        lambda value: "—" if pd.isna(value) else f"{value:,.2f}"
    )
    display["Panggilan Naif"] = display["Panggilan Naif"].map(
        lambda value: "—" if pd.isna(value) else f"{int(value):,}"
    )
    return display


def _render_scale_selector(options: list[str], key: str) -> str:
    return st.radio(
        "Skala grafik",
        options,
        index=len(options) - 1,
        horizontal=True,
        key=key,
    )


def _render_empirical_section(analysis: pd.DataFrame, note: str) -> None:
    st.subheader("Uji empiris terhadap teori")
    st.caption(
        "Eksponen dan laju pertumbuhan dihitung dengan regresi kuadrat terkecil pada data "
        "log-log. Prediksi teori menjadi pembanding; R² menunjukkan kecocokan garis regresi."
    )
    st.dataframe(analysis, hide_index=True)
    st.caption(note)


def _render_length_tab() -> None:
    st.markdown(
        "Dua string sintetis tanpa token yang sama dipakai agar rekursif naif selalu berada "
        "di kasus terburuk. Iteratif dan rekursif + memo diukur untuk setiap panjang `L` token."
    )
    sizes_text = st.text_input(
        "Daftar ukuran panjang token (pisahkan koma)",
        value="1,5,10,11,20,30,40,50,75,100,150,200",
        key="bench_len_sizes",
    )
    st.caption(
        f"Rekursif naif hanya dijalankan sampai L ≤ {NAIVE_BENCH_MAX_LEN} token "
        f"(batas {NAIVE_BENCH_MAX_CALLS:,} panggilan). Ukuran lebih besar ditandai timeout atau dilewati."
    )
    if st.button("Jalankan Benchmark Panjang", type="primary", key="bench_len_run"):
        sizes = parse_sizes(sizes_text)
        if not sizes:
            st.warning("Masukkan minimal satu ukuran positif.")
        else:
            with st.spinner("Menjalankan benchmark panjang judul..."):
                bench_df = run_length_benchmark(sizes)
            save_csv(bench_df, BENCH_LEN_PATH)
            st.session_state["bench_len_df"] = bench_df

    bench_df, source = _load_benchmark("bench_len_df", BENCH_LEN_PATH)
    if bench_df is None:
        st.info("Klik tombol untuk menjalankan benchmark.")
        return

    st.caption(f"Menampilkan hasil benchmark dari {source}.")
    st.dataframe(_format_length_table(bench_df), hide_index=True)
    scale_label = _render_scale_selector(list(LENGTH_SCALES), "bench_len_scale")
    fig = make_length_chart(bench_df, LENGTH_SCALES[scale_label])
    st.pyplot(fig)
    plt.close(fig)
    _download_benchmark_button(
        bench_df,
        "Unduh benchmark panjang (CSV)",
        "benchmark_panjang.csv",
        "bench_len_download",
    )
    st.markdown(
        "Iteratif dan rekursif + memo mengikuti pertumbuhan polinomial `Θ(n·m)`. Rekursif naif "
        "meledak secara eksponensial `O(2^(n+m))`, sehingga tidak layak untuk input besar."
    )
    _render_empirical_section(
        analyze_length_scaling(bench_df),
        "Baris waktu rekursif naif dapat menyimpang karena noise dan jumlah titik yang sedikit; "
        "baris panggilan memakai jumlah pemanggilan fungsi yang deterministik.",
    )


def _render_scan_tab(df: pd.DataFrame) -> None:
    st.markdown(
        "Judul acuan dibandingkan dengan `N` judul pertama dataset. Biaya totalnya "
        "`O(N · n · m)`, linear terhadap jumlah judul yang dipindai."
    )
    query = title_picker("Judul acuan benchmark", "bench_scan", df)
    sizes_scan_text = st.text_input(
        "Daftar ukuran jumlah judul (pisahkan koma)",
        value="1,10,100,1000,5000,10000",
        key="bench_scan_sizes",
    )
    st.caption(
        "Rekursif naif tidak dijalankan pada mode ini karena terlalu lambat; "
        "perbandingan memakai rekursif + memoization."
    )
    if st.button("Jalankan Benchmark Pemindaian", type="primary", key="bench_scan_run"):
        if not query:
            st.warning("Pilih judul acuan terlebih dahulu.")
        else:
            sizes = parse_sizes(sizes_scan_text)
            if not sizes:
                st.warning("Masukkan minimal satu ukuran positif.")
            else:
                query_tokens = lc.tokenize(query)
                with st.spinner("Menjalankan benchmark pemindaian..."):
                    scan_df = run_scan_benchmark(query_tokens, df, sizes)
                save_csv(scan_df, BENCH_SCAN_PATH)
                st.session_state["bench_scan_df"] = scan_df
                st.session_state["bench_scan_query"] = query

    scan_df, source = _load_benchmark("bench_scan_df", BENCH_SCAN_PATH)
    if scan_df is None:
        st.info("Klik tombol untuk menjalankan benchmark.")
        return

    st.caption(f"Menampilkan hasil benchmark dari {source}.")
    st.dataframe(scan_df, hide_index=True)
    scale_label = _render_scale_selector(list(SCAN_SCALES), "bench_scan_scale")
    fig = make_scan_chart(scan_df, SCAN_SCALES[scale_label])
    st.pyplot(fig)
    plt.close(fig)
    _download_benchmark_button(
        scan_df,
        "Unduh benchmark pemindaian (CSV)",
        "benchmark_scan.csv",
        "bench_scan_download",
    )
    st.markdown(
        "Kedua algoritma tumbuh linear terhadap `N`. Rekursif + memo memiliki konstanta lebih "
        "besar karena overhead pemanggilan fungsi dan dictionary, tetapi kelas kompleksitas totalnya "
        "tetap `Θ(N · n · m)`."
    )
    _render_empirical_section(
        analyze_scan_scaling(scan_df),
        "Eksponen mendekati 1 berarti total waktu tumbuh linear terhadap jumlah judul yang dipindai.",
    )


def render(df: pd.DataFrame) -> None:
    page_header(
        "Benchmark & Grafik",
        "Tentukan ukuran masukan, bandingkan waktu iteratif dan rekursif dalam tabel, "
        "lalu lihat pertumbuhannya terhadap kurva teori.",
    )

    tab_len, tab_scan = st.tabs(["Panjang judul (token)", "Jumlah judul dipindai"])
    with tab_len:
        _render_length_tab()
    with tab_scan:
        _render_scan_tab(df)
