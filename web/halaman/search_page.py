import pandas as pd
import streamlit as st

from algoritma import lcs as lc
from web import ui
from web.benchmark import scan
from web.config import ALGO_ITER, ALGO_NAIVE, ALGOS

NAIVE_LIMIT = 100


def render(df: pd.DataFrame) -> None:
    ui.header("Cari judul yang mirip")
    limits = {ui.count(n): n for n in (100, 1000, 10000)} | {"Semua": len(df)}
    with st.container(key="kartu_cari"):
        query = ui.title_picker(
            "judul acuan", "cari", df, "harga emas antam naik", "Harga Emas Antam Naik Rp 7.000"
        )
        left, right = st.columns([1.3, 1], gap="large")
        algo = left.segmented_control("Algoritma", ALGOS, default=ALGO_ITER, required=True)
        limit = limits[right.segmented_control(
            "Jumlah judul dipindai", list(limits), default="1.000", required=True
        )]
        blocked = algo == ALGO_NAIVE and limit > NAIVE_LIMIT
        if blocked:
            st.warning("Rekursif hanya bisa memindai 100 judul karena terlalu lambat.")
        clicked = st.button("Cari judul", type="primary", disabled=blocked or not query)

    if clicked:
        with st.spinner(f"Memindai {ui.count(limit)} judul..."):
            try:
                result, ms = scan(lc.tokenize(query), df, limit, algo)
            except lc.CallLimitExceeded:
                st.error("Rekursif dihentikan. Pilih judul acuan yang lebih pendek.")
                return
        st.session_state["cari"] = (query, algo, len(result), result, ms)

    if "cari" not in st.session_state:
        return
    query_shown, algo_shown, total, result, ms = st.session_state["cari"]
    best = result[result["title"] != query_shown].nlargest(10, "skor")
    ui.stat_cards([
        ("Waktu pemindaian", ui.number(ms), "ms", algo_shown),
        ("Judul dipindai", ui.count(total), "", f"{ui.number(ms / total)} ms per judul"),
    ])
    with st.container(key="kartu_hasil"):
        st.subheader("10 judul paling mirip", anchor=False)
        st.caption(f"Acuan: {query_shown}")
        ui.table(
            ["Judul", "Kategori", "Kata sama", "Skor"],
            [
                [r.title, r.category, r.lcs, f"{ui.number(r.skor * 100)}%"]
                for r in best.itertuples()
            ],
        )
