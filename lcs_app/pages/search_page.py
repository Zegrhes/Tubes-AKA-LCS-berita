import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import lcs_core as lc
from lcs_app.charts import make_time_lapse_chart, make_timing_bar_chart
from lcs_app.components import title_picker
from lcs_app.config import (
    ALGO_ITER,
    ALGO_MEMO,
    ALGO_NAIVE,
    ALGOS,
    NAIVE_SEARCH_MAX_LIMIT,
    PALETTE,
)
from lcs_app.search import run_search
from lcs_app.theme import page_header, style_axes


def _run_algorithm_comparison(
    query_tokens: tuple[str, ...],
    df: pd.DataFrame,
    limit: int,
    selected_algos: list[str],
    progress,
) -> tuple[list[dict], pd.DataFrame, object]:
    timing_rows = []
    first_result = None
    first_sims = None

    for algo in selected_algos:
        progress.progress(0.0, text=f"Menjalankan {algo}...")
        with st.spinner(f"Memindai {limit:,} judul dengan {algo}..."):
            result, elapsed_ms, sims, checkpoints = run_search(
                query_tokens, df, limit, algo, progress_bar=progress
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
    shown.insert(0, "Rank", range(1, len(shown) + 1))
    return shown, label


def _render_similarity_histogram(state: dict) -> None:
    with st.expander("Distribusi similarity pada judul yang dipindai"):
        fig, ax = plt.subplots(figsize=(8, 3.2), facecolor=PALETTE["paper"])
        ax.hist(
            state["sims"], bins=20, color=PALETTE["teal"], edgecolor=PALETTE["paper"]
        )
        if state["mode"] == "Threshold":
            ax.axvline(
                state["threshold"],
                color=PALETTE["rust"],
                linestyle="--",
                label=f"Threshold {state['threshold']:.2f}",
            )
            ax.legend()
        ax.set_xlabel("Similarity")
        ax.set_ylabel("Frekuensi")
        ax.set_title(f"Distribusi similarity terhadap {state['limit']:,} judul")
        style_axes(ax)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)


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
    m3.metric("Algoritma tercepat", fastest_row["Algoritma"])
    m4.metric("Waktu tercepat", f"{fastest_row['_time_ms']:.2f} ms")

    st.markdown(
        f"**Acuan:** {state['query']}  \n"
        f"**Mode:** {mode_label} · **Algoritma:** {', '.join(state['algos'])}"
    )

    st.subheader("Perbandingan algoritma")
    st.caption(
        "Semua algoritma menghasilkan panjang LCS yang sama; perbedaan ada pada waktu eksekusi "
        "dan rata-rata waktu per judul. Waktu yang diukur adalah waktu komputasi LCS saja, "
        "tanpa overhead rendering progress bar maupun grafik."
    )
    timing_display = pd.DataFrame(
        [
            {key: value for key, value in row.items() if not key.startswith("_")}
            for row in timing_rows
        ]
    )
    st.dataframe(timing_display, hide_index=True)

    fig = make_timing_bar_chart(
        [{"algo": row["Algoritma"], "time_ms": row["_time_ms"]} for row in timing_rows],
        title="Total Waktu Pencarian per Algoritma",
    )
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Time lapse pemindaian")
    st.caption(
        "Sumbu X = jumlah judul yang sudah dianalisis; sumbu Y = waktu komputasi kumulatif sejak "
        "pemindaian dimulai. Setiap garis mewakili satu algoritma."
    )
    fig = make_time_lapse_chart(timing_rows)
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Hasil pencarian")
    display = shown.copy()
    display["Similarity"] = display["Similarity"].map(lambda value: f"{value:.2%}")
    if len(display) > 500:
        st.caption(
            f"Menampilkan 500 dari {len(display):,} hasil; unduh CSV untuk semua hasil."
        )
        display = display.head(500)
    st.dataframe(display, hide_index=True)

    csv_bytes = shown.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Unduh hasil CSV",
        data=csv_bytes,
        file_name="hasil_pencarian_lcs.csv",
        mime="text/csv",
        key="search_download",
    )
    _render_similarity_histogram(state)


def render(df: pd.DataFrame) -> None:
    page_header(
        "Demo 2 · Pencarian Kemiripan",
        "Cari Judul Mirip",
        "Pilih satu judul acuan, cari judul yang mirip memakai LCS, dan bandingkan "
        "beberapa algoritma sekaligus pada batas jumlah judul yang kamu tentukan.",
    )

    query = title_picker("Judul acuan", "search", df)

    st.markdown(
        '<div class="field-label">Algoritma yang dibandingkan</div>',
        unsafe_allow_html=True,
    )
    selected_algos = st.multiselect(
        "Algoritma",
        ALGOS,
        default=[ALGO_ITER, ALGO_MEMO],
        key="search_algos",
        label_visibility="collapsed",
        help="Bisa pilih lebih dari satu. Semua algoritma menghasilkan LCS yang sama; "
        "tabel dan grafik membandingkan waktu eksekusinya.",
    )
    if ALGO_NAIVE in selected_algos:
        st.caption(
            "Rekursif naif berjalan eksponensial: 100 judul dengan acuan ±9 token bisa memakan "
            "±8 detik. Di halaman ini rekursif naif dibatasi maksimal 100 judul."
        )

    c1, c2, c3 = st.columns(3)
    mode = c1.radio("Mode hasil", ["Top-N", "Threshold"], key="search_mode")
    limit_options = [10, 25, 100, 1000, 5000, 10000, 50000, "Semua"]
    limit_choice = c2.selectbox(
        "Batas judul dipindai",
        limit_options,
        index=5,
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

    if st.button("Cari Judul Mirip", type="primary", key="search_run"):
        if not query:
            st.warning("Pilih judul acuan terlebih dahulu.")
        elif not selected_algos:
            st.warning("Pilih minimal satu algoritma.")
        elif ALGO_NAIVE in selected_algos and limit > NAIVE_SEARCH_MAX_LIMIT:
            st.error(
                f"Rekursif naif dibatasi maksimal {NAIVE_SEARCH_MAX_LIMIT} judul karena "
                "kompleksitasnya eksponensial. Kurangi batas judul atau hapus Rekursif Naif "
                "dari pilihan algoritma."
            )
        else:
            query_tokens = lc.tokenize(query)
            progress = st.progress(0.0, text="Menghitung LCS...")
            try:
                timing_rows, first_result, first_sims = _run_algorithm_comparison(
                    query_tokens, df, limit, selected_algos, progress
                )
                progress.empty()
                st.session_state["search_result"] = {
                    "query": query,
                    "query_tokens": query_tokens,
                    "limit": limit,
                    "mode": mode,
                    "top_n": top_n,
                    "threshold": threshold,
                    "result": first_result,
                    "sims": first_sims,
                    "timing_rows": timing_rows,
                    "algos": list(selected_algos),
                }
            except RuntimeError as exc:
                progress.empty()
                st.error(str(exc))

    state = st.session_state.get("search_result")
    if state:
        _render_results(state)
