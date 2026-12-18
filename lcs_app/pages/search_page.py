import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import lcs_core as lc
from lcs_app.charts import make_time_lapse_chart, make_timing_chart
from lcs_app.components import render_empirical_section, title_picker
from lcs_app.config import (
    ALGO_ITER,
    ALGO_MEMO,
    ALGO_NAIVE,
    ALGO_SHORT,
    NAIVE_SEARCH_MAX_LIMIT,
    PALETTE,
)
from lcs_app.empirical import analyze_time_lapse_scaling
from lcs_app.search import run_search
from lcs_app.theme import page_header, style_axes

LIMIT_OPTIONS = [10, 25, 100, 1000, 5000, 10000, 50000, "Semua"]
DEFAULT_LIMIT_INDEX = 3
DISPLAY_ROW_LIMIT = 500


def _run_algorithm_comparison(
    query_tokens: tuple[str, ...],
    df: pd.DataFrame,
    limit: int,
    selected_algos: list[str],
    progress=None,
) -> tuple[list[dict], pd.DataFrame, object]:
    timing_rows = []
    first_result = None
    first_sims = None
    total_algos = len(selected_algos)

    for position, algo in enumerate(selected_algos):
        start_fraction = position / total_algos
        end_fraction = (position + 1) / total_algos
        if progress is not None:
            progress.progress(
                start_fraction,
                text=f"Menjalankan {algo} ({position + 1}/{total_algos})...",
            )
        result, elapsed_ms, sims, checkpoints = run_search(
            query_tokens,
            df,
            limit,
            algo,
            progress_bar=progress,
            progress_range=(start_fraction, end_fraction),
        )
        timing_rows.append(
            {
                "Algoritma": algo,
                "Total waktu (ms)": round(elapsed_ms, 3),
                "Rata-rata per judul (ms)": round(elapsed_ms / max(1, limit), 5),
                "_time_ms": elapsed_ms,
                "_checkpoints": checkpoints,
            }
        )
        if first_result is None:
            first_result = result
            first_sims = sims

    fastest = min(row["_time_ms"] for row in timing_rows)
    for row in timing_rows:
        row["Rasio vs tercepat"] = round(row["_time_ms"] / fastest, 2)
    return timing_rows, first_result, first_sims


def _select_results(
    result: pd.DataFrame, mode: str, top_n: int | None, threshold: float | None
) -> tuple[pd.DataFrame, str]:
    sort_columns = ["Similarity", "LCS", "Judul"]
    order = [False, False, True]
    if mode == "Top-N":
        shown = result.sort_values(sort_columns, ascending=order).head(top_n)
        label = f"Top-{top_n}"
    else:
        shown = result[result["Similarity"] >= threshold].sort_values(
            sort_columns, ascending=order
        )
        label = f"Similarity ≥ {threshold:.2f}"
    shown = shown.reset_index(drop=True)
    shown.insert(0, "Peringkat", range(1, len(shown) + 1))
    return shown, label


def _render_similarity_histogram(state: dict) -> None:
    with st.expander("Distribusi similarity pada judul yang dipindai"):
        fig, ax = plt.subplots(figsize=(8.5, 3.3), facecolor=PALETTE["background"])
        ax.hist(
            state["sims"],
            bins=20,
            range=(0, 1),
            color=PALETTE["teal"],
            edgecolor=PALETTE["background"],
        )
        if state["mode"] == "Threshold":
            ax.axvline(
                state["threshold"],
                color=PALETTE["amber"],
                linestyle="--",
                label=f"Threshold {state['threshold']:.2f}",
            )
            ax.legend()
        ax.set_xlim(0, 1)
        ax.set_xlabel("Similarity")
        ax.set_ylabel("Frekuensi")
        ax.set_title(
            f"Distribusi similarity terhadap {state['limit']:,} judul", loc="left"
        )
        style_axes(ax)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)


def _render_result_table(shown: pd.DataFrame) -> None:
    if shown.empty:
        st.info(
            "Tidak ada judul di atas ambang similarity. "
            "Turunkan threshold atau perbesar batas judul yang dipindai."
        )
        return

    display = shown.copy()
    display["Similarity"] = (display["Similarity"] * 100).round(1)
    if len(display) > DISPLAY_ROW_LIMIT:
        st.caption(
            f"Menampilkan {DISPLAY_ROW_LIMIT} dari {len(display):,} hasil; unduh CSV untuk semua hasil."
        )
        display = display.head(DISPLAY_ROW_LIMIT)

    st.dataframe(
        display,
        hide_index=True,
        column_config={
            "Peringkat": st.column_config.NumberColumn("Peringkat", width="small"),
            "LCS": st.column_config.NumberColumn("LCS", width="small"),
            "Similarity": st.column_config.ProgressColumn(
                "Similarity",
                min_value=0,
                max_value=100,
                format="%.1f%%",
            ),
        },
    )


def _render_results(state: dict) -> None:
    st.markdown("---")
    shown, mode_label = _select_results(
        state["result"], state["mode"], state["top_n"], state["threshold"]
    )

    timing_rows = state["timing_rows"]
    fastest_row = min(timing_rows, key=lambda row: row["_time_ms"])
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Judul dipindai", f"{state['limit']:,}")
    m2.metric("Jumlah hasil", f"{len(shown):,}")
    m3.metric("Algoritma tercepat", ALGO_SHORT[fastest_row["Algoritma"]])
    m4.metric("Waktu tercepat", f"{fastest_row['_time_ms']:.2f} ms")

    st.markdown(
        f"**Acuan:** {state['query']}  \n"
        f"**Mode:** {mode_label}  \n"
        f"**Algoritma:** {', '.join(state['algos'])}"
    )

    st.subheader("Perbandingan algoritma")
    st.caption(
        "Semua algoritma menghasilkan LCS yang sama. Waktu yang diukur hanya komputasi LCS, "
        "tanpa rendering grafik."
    )
    timing_display = pd.DataFrame(
        [
            {key: value for key, value in row.items() if not key.startswith("_")}
            for row in timing_rows
        ]
    )
    st.dataframe(timing_display, hide_index=True)

    fig = make_timing_chart(
        [{"algo": row["Algoritma"], "time_ms": row["_time_ms"]} for row in timing_rows],
        title="Total Waktu Pencarian per Algoritma",
    )
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Time lapse pemindaian")
    st.caption(
        "Jumlah judul yang sudah dianalisis terhadap waktu komputasi kumulatif. "
        "Setiap garis mewakili satu algoritma."
    )
    fig = make_time_lapse_chart(timing_rows)
    st.pyplot(fig)
    plt.close(fig)

    render_empirical_section(
        analyze_time_lapse_scaling(timing_rows),
        "Waktu kumulatif dihitung dari checkpoint time lapse. Eksponen mendekati 1 berarti "
        "waktu bertambah linear terhadap jumlah judul yang dianalisis.",
    )

    st.subheader("Hasil pencarian")
    _render_result_table(shown)

    if not shown.empty:
        csv_bytes = shown.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Unduh hasil CSV",
            data=csv_bytes,
            file_name="hasil_pencarian_lcs.csv",
            mime="text/csv",
            key="search_download",
        )

    _render_similarity_histogram(state)


def _render_controls(df: pd.DataFrame) -> dict:
    query = title_picker("Judul acuan", "search", df)

    st.markdown(
        '<div class="field-label">Algoritma yang dibandingkan</div>',
        unsafe_allow_html=True,
    )
    algorithm_columns = st.columns(3)
    use_iterative = algorithm_columns[0].checkbox(
        ALGO_ITER, value=True, key="search_use_iter"
    )
    use_memo = algorithm_columns[1].checkbox(
        ALGO_MEMO, value=True, key="search_use_memo"
    )
    use_naive = algorithm_columns[2].checkbox(
        ALGO_NAIVE, value=False, key="search_use_naive"
    )
    selected_algos = [
        algo
        for algo, enabled in [
            (ALGO_ITER, use_iterative),
            (ALGO_MEMO, use_memo),
            (ALGO_NAIVE, use_naive),
        ]
        if enabled
    ]
    if use_naive:
        st.caption(
            "Rekursif naif tumbuh eksponensial. Pada dataset ini, 100 judul dengan acuan "
            f"±9 token memakan sekitar 8 detik, sehingga dibatasi maksimal {NAIVE_SEARCH_MAX_LIMIT} judul."
        )

    c1, c2, c3 = st.columns(3)
    mode = c1.radio(
        "Mode hasil", ["Top-N", "Threshold"], horizontal=True, key="search_mode"
    )
    limit_choice = c2.selectbox(
        "Batas judul dipindai",
        LIMIT_OPTIONS,
        index=DEFAULT_LIMIT_INDEX,
        key="search_limit",
        help="Jumlah judul dari dataset yang dipindai, mulai dari baris pertama.",
    )
    if mode == "Top-N":
        top_n = c3.slider("Jumlah Top-N", 5, 100, 10, step=5, key="search_topn")
        threshold = None
    else:
        top_n = None
        threshold = c3.slider(
            "Similarity minimum", 0.0, 1.0, 0.4, step=0.05, key="search_threshold"
        )

    limit = len(df) if limit_choice == "Semua" else int(limit_choice)
    return {
        "query": query,
        "selected_algos": selected_algos,
        "mode": mode,
        "limit": limit,
        "top_n": top_n,
        "threshold": threshold,
    }


def render(df: pd.DataFrame) -> None:
    page_header(
        "Cari Judul Mirip",
        "Pilih judul acuan, tentukan batas dan algoritma, lalu tekan Mulai Pencarian.",
    )

    controls = _render_controls(df)
    selected_algos = controls["selected_algos"]
    limit = controls["limit"]
    has_algorithm = bool(selected_algos)
    has_query = bool(controls["query"])
    naive_blocked = ALGO_NAIVE in selected_algos and limit > NAIVE_SEARCH_MAX_LIMIT
    can_run = has_query and has_algorithm and not naive_blocked
    run_clicked = st.button(
        "Mulai Pencarian",
        type="primary",
        key="search_run",
        disabled=not can_run,
    )

    if not has_query:
        st.warning("Pilih judul acuan terlebih dahulu.")
        return
    if not has_algorithm:
        st.warning("Pilih minimal satu algoritma untuk dijalankan.")
        return
    if naive_blocked:
        st.warning(
            f"Rekursif naif dibatasi maksimal {NAIVE_SEARCH_MAX_LIMIT} judul. "
            "Pilih batas 10, 25, atau 100, atau hapus centang Rekursif Naif."
        )
        return

    cache_key = (controls["query"], tuple(selected_algos), limit)
    if run_clicked:
        query_tokens = lc.tokenize(controls["query"])
        progress = st.progress(0.0, text="Menyiapkan pencarian...")
        try:
            with st.spinner("Menghitung kemiripan..."):
                timing_rows, first_result, first_sims = _run_algorithm_comparison(
                    query_tokens, df, limit, selected_algos, progress
                )
        except RuntimeError as exc:
            progress.empty()
            st.error(str(exc))
            return
        progress.empty()
        scan_data = {
            "query": controls["query"],
            "query_tokens": query_tokens,
            "limit": limit,
            "result": first_result,
            "sims": first_sims,
            "timing_rows": timing_rows,
            "algos": list(selected_algos),
        }
        st.session_state["search_cache"] = {"key": cache_key, "data": scan_data}

    cached = st.session_state.get("search_cache")
    if cached is None:
        st.info(
            "Tekan Mulai Pencarian untuk memindai judul dan membandingkan algoritma."
        )
        return
    if cached["key"] != cache_key:
        st.info(
            "Pilihan pencarian sudah berubah. Tekan Mulai Pencarian untuk memperbarui hasil."
        )

    state = {
        **cached["data"],
        "mode": controls["mode"],
        "top_n": controls["top_n"],
        "threshold": controls["threshold"],
    }
    _render_results(state)
