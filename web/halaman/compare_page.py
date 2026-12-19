import time

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from algoritma import lcs as lc
from web.charts import make_timing_chart
from web.components import title_picker
from web.config import ALGO_ITER, ALGO_MEMO, ALGO_NAIVE, NAIVE_MAX_CALLS
from web.theme import page_header


def _measure_iterative(tok_a: tuple[str, ...], tok_b: tuple[str, ...]) -> dict:
    start = time.perf_counter()
    length = lc.lcs_iterative(tok_a, tok_b)
    elapsed = (time.perf_counter() - start) * 1000
    return {
        "algo": ALGO_ITER,
        "time_ms": elapsed,
        "length": length,
        "calls": f"{len(tok_a) * len(tok_b):,} iterasi DP",
        "status": "selesai",
    }


def _measure_memo(tok_a: tuple[str, ...], tok_b: tuple[str, ...]) -> dict:
    start = time.perf_counter()
    length, calls = lc.lcs_recursive_memo(tok_a, tok_b)
    elapsed = (time.perf_counter() - start) * 1000
    return {
        "algo": ALGO_MEMO,
        "time_ms": elapsed,
        "length": length,
        "calls": f"{calls:,} panggilan fungsi",
        "status": "selesai",
    }


def _measure_naive(tok_a: tuple[str, ...], tok_b: tuple[str, ...]) -> dict:
    start = time.perf_counter()
    try:
        length, calls = lc.lcs_recursive_naive(tok_a, tok_b, max_calls=NAIVE_MAX_CALLS)
        elapsed = (time.perf_counter() - start) * 1000
        return {
            "algo": ALGO_NAIVE,
            "time_ms": elapsed,
            "length": length,
            "calls": f"{calls:,} panggilan fungsi",
            "status": "selesai",
        }
    except lc.CallLimitExceeded:
        elapsed = (time.perf_counter() - start) * 1000
        return {
            "algo": ALGO_NAIVE,
            "time_ms": elapsed,
            "length": None,
            "calls": f">{NAIVE_MAX_CALLS:,}",
            "status": "timeout (batas panggilan tercapai)",
        }


def _run_algorithms(
    tok_a: tuple[str, ...], tok_b: tuple[str, ...], selected: list[str]
) -> list[dict]:
    measurers = {
        ALGO_ITER: _measure_iterative,
        ALGO_MEMO: _measure_memo,
        ALGO_NAIVE: _measure_naive,
    }
    return [measurers[algo](tok_a, tok_b) for algo in selected]


def _render_result(result: dict) -> None:
    tok_a = result["tok_a"]
    tok_b = result["tok_b"]
    lcs_len = result["lcs_len"]
    sim = lc.similarity(lcs_len, tok_a, tok_b)

    st.markdown("---")
    st.subheader("Hasil perbandingan")

    tc1, tc2 = st.columns(2, gap="large")
    with tc1:
        st.caption("Judul pertama")
        st.markdown(f"**{result['title_a']}**")
        st.code(", ".join(tok_a), language=None)
    with tc2:
        st.caption("Judul kedua")
        st.markdown(f"**{result['title_b']}**")
        st.code(", ".join(tok_b), language=None)

    m1, m2, m3 = st.columns(3)
    m1.metric("Panjang LCS", lcs_len)
    m2.metric("Similarity", f"{sim:.2%}")
    m3.metric("Token judul 1 / 2", f"{len(tok_a)} / {len(tok_b)}")

    rows = result["rows"]
    timing_tab, detail_tab = st.tabs(["Running Time", "Tabel DP & Subsequence"])
    with timing_tab:
        table = pd.DataFrame(
            [
                {
                    "Algoritma": row["algo"],
                    "Waktu (ms)": None
                    if row["time_ms"] is None
                    else round(row["time_ms"], 4),
                    "Panjang LCS": row["length"],
                    "Pemanggilan / operasi": row["calls"],
                    "Status": row["status"],
                }
                for row in rows
            ]
        )
        st.dataframe(table, hide_index=True)

        if any(row["time_ms"] is not None for row in rows):
            fig = make_timing_chart(rows)
            st.pyplot(fig)
            plt.close(fig)

        st.caption(
            "Iteratif memakai DP bottom-up O(n·m). Rekursif dengan memoisasi menyimpan submasalah "
            "(top-down, Θ(n·m)). Naive recursion menghitung ulang submasalah yang sama sehingga "
            "waktunya eksponensial."
        )

    with detail_tab:
        st.markdown(
            f"**Subsequence LCS ({lcs_len} token):** "
            f"`{' '.join(result['sequence']) or '(kosong)'}`"
        )
        if len(tok_a) * len(tok_b) <= 5000:
            dp = result["dp"]
            row_labels = ["∅"] + [f"{i}: {tok}" for i, tok in enumerate(tok_a, start=1)]
            col_labels = ["∅"] + [f"{j}: {tok}" for j, tok in enumerate(tok_b, start=1)]
            dp_df = pd.DataFrame(dp, index=row_labels, columns=col_labels)
            st.dataframe(dp_df, height=min(600, 45 + 35 * len(dp_df)))
        else:
            st.info("Tabel DP terlalu besar untuk ditampilkan.")


def render(df: pd.DataFrame) -> None:
    page_header(
        "Bandingkan Dua Judul",
        "Pilih dua judul, centang algoritma yang ingin dibandingkan, lalu tekan "
        "Mulai Perbandingan.",
    )

    col1, col2 = st.columns(2, gap="large")
    with col1:
        title_a = title_picker("Judul pertama", "cmp_a", df)
    with col2:
        title_b = title_picker("Judul kedua", "cmp_b", df)

    st.markdown(
        '<div class="field-label">Algoritma yang dijalankan</div>',
        unsafe_allow_html=True,
    )
    a1, a2, a3 = st.columns(3)
    algorithm_controls = [
        (ALGO_ITER, a1.checkbox(ALGO_ITER, value=True, key="cmp_use_iter")),
        (ALGO_MEMO, a2.checkbox(ALGO_MEMO, value=True, key="cmp_use_memo")),
        (ALGO_NAIVE, a3.checkbox(ALGO_NAIVE, value=True, key="cmp_use_naive")),
    ]
    st.caption(
        "Naive recursion dibatasi 3.000.000 panggilan fungsi per perbandingan. "
        "Jika batas tercapai, statusnya menjadi timeout."
    )

    selected = [algo for algo, enabled in algorithm_controls if enabled]
    can_run = bool(title_a and title_b and selected)
    run_clicked = st.button(
        "Mulai Perbandingan",
        type="primary",
        key="cmp_run",
        disabled=not can_run,
    )

    if not title_a or not title_b:
        st.warning("Pilih kedua judul terlebih dahulu.")
        return
    if not selected:
        st.warning("Pilih minimal satu algoritma.")
        return

    cache_key = (title_a, title_b, tuple(selected))
    if run_clicked:
        tok_a = lc.tokenize(title_a)
        tok_b = lc.tokenize(title_b)
        with st.spinner("Menghitung LCS..."):
            lcs_len, sequence, dp = lc.lcs_table(tok_a, tok_b)
            result = {
                "title_a": title_a,
                "title_b": title_b,
                "tok_a": tok_a,
                "tok_b": tok_b,
                "rows": _run_algorithms(tok_a, tok_b, selected),
                "lcs_len": lcs_len,
                "sequence": sequence,
                "dp": dp,
            }
        st.session_state["cmp_cache"] = {"key": cache_key, "result": result}

    cached = st.session_state.get("cmp_cache")
    if cached is None:
        st.info("Tekan Mulai Perbandingan untuk menghitung LCS dan waktu.")
        return
    if cached["key"] != cache_key:
        st.info(
            "Pilihan sudah berubah. Tekan Mulai Perbandingan untuk memperbarui hasil."
        )

    _render_result(cached["result"])
