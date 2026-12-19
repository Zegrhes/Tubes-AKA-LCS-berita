import pandas as pd
import streamlit as st

from web import ui
from web.benchmark import CASES, run_benchmark
from web.charts import time_chart
from web.config import ALGO_ITER, ALGO_MEMO, ALGO_NAIVE, ALGOS

PRESETS = {
    "Kecil": [2, 4, 6, 8, 10, 12],
    "Sedang": [10, 50, 100, 200, 400],
    "Besar": [200, 600, 1000, 1500, 2000],
}
CUSTOM = "Atur sendiri"
MAX_SIZE = 3000


@st.cache_resource(show_spinner=False)
def _default_result(_titles: list) -> pd.DataFrame:
    return run_benchmark("Terburuk", PRESETS["Kecil"], ALGOS, _titles)


def _controls(card) -> tuple[list[str], list[int], str, bool]:
    with card:
        left, right = st.columns([1.3, 1], gap="large")
        algos = left.pills("Algoritma", ALGOS, selection_mode="multi", default=ALGOS)
        case = right.segmented_control("Kasus", CASES, default=CASES[0], required=True)
        left, right = st.columns([1.3, 1], gap="large", vertical_alignment="bottom")
        preset = left.segmented_control(
            "Ukuran input", [*PRESETS, CUSTOM], default="Kecil", required=True
        )
        if preset == CUSTOM:
            text = left.text_input("Jumlah kata, pisahkan dengan koma", "5, 10, 100, 500")
            sizes = sorted({int(p) for p in text.replace(" ", "").split(",") if p.isdigit()})
            sizes = [n for n in sizes if 0 < n <= MAX_SIZE]
            if not sizes:
                left.caption(f"Isi angka 1 sampai {ui.count(MAX_SIZE)}.")
        else:
            sizes = PRESETS[preset]
            left.caption(f"{', '.join(ui.count(n) for n in sizes)} kata per judul")
        clicked = right.button(
            "Jalankan pengujian", type="primary", width="stretch",
            disabled=not (algos and sizes),
        )
        if not algos:
            right.caption("Pilih minimal satu algoritma.")
    return [a for a in ALGOS if a in algos], sizes, case, clicked


def _summary(data: pd.DataFrame) -> None:
    done = data.dropna(subset=["ms"])
    if done.empty:
        return
    # dibandingkan pada ukuran terbesar yang diselesaikan semua algoritma
    shared = done.groupby("n")["Algoritma"].nunique()
    n = shared[shared == shared.max()].index.max()
    at_n = done[done["n"] == n].sort_values("ms")
    fastest = at_n["ms"].iloc[0]
    stopped = [
        (algo, "-", "", f"Dihentikan sebelum {ui.count(n)} kata")
        for algo in data["Algoritma"].unique()
        if algo not in set(at_n["Algoritma"])
    ]
    ui.stat_cards([
        (
            row.Algoritma,
            ui.number(row.ms),
            "ms",
            f"Tercepat pada {ui.count(n)} kata" if row.ms == fastest
            else f"{ui.number(row.ms / fastest)} kali waktu {at_n['Algoritma'].iloc[0].lower()}",
        )
        for row in at_n.itertuples()
    ] + stopped)


def _table(data: pd.DataFrame) -> None:
    algos = [a for a in ALGOS if a in set(data["Algoritma"])]
    counted = [a for a in (ALGO_NAIVE, ALGO_MEMO) if a in algos]
    columns = ["Kata"] + [f"{a} (ms)" for a in algos] + [
        "Pemanggilan fungsi rekursif" if a == ALGO_NAIVE else "Pemanggilan fungsi memoisasi" for a in counted
    ]
    rows = []
    for n, group in data.groupby("n"):
        by_algo = group.set_index("Algoritma")
        times = [by_algo.loc[a, "ms"] for a in algos]
        calls = [by_algo.loc[a, "panggilan"] for a in counted]
        rows.append(
            [ui.count(n)]
            + ["dihentikan" if pd.isna(t) else ui.number(t) for t in times]
            + ["-" if pd.isna(c) else ui.count(int(c)) for c in calls]
        )
    ui.table(columns, rows)


def render(df: pd.DataFrame) -> None:
    ui.header(
        "Iteratif atau rekursif, mana lebih cepat?",
        "Waktu menghitung LCS dua judul berita, diukur langsung saat pengujian dijalankan.",
    )
    titles = df["tokens"].tolist()
    card = st.container(key="kartu_atur")
    algos, sizes, case, clicked = _controls(card)
    key = (case, tuple(sizes), tuple(algos))

    if "uji" not in st.session_state:
        with st.spinner("Mengukur contoh awal..."):
            data = _default_result(titles)
        st.session_state["uji"] = (("Terburuk", tuple(PRESETS["Kecil"]), tuple(ALGOS)), data)
    if clicked:
        data = run_benchmark(case, sizes, algos, titles, st.progress(0.0))
        st.session_state["uji"] = (key, data)

    shown_key, data = st.session_state["uji"]
    if shown_key != key:
        with card, st.container(
            key="peringatan", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"
        ):
            st.markdown("Pengaturan berubah. Tekan Jalankan pengujian untuk memperbarui hasil.", width="stretch")
            st.markdown(":material/warning:", width="content")

    _summary(data)
    with st.container(key="kartu_grafik"):
        title, scale = st.columns([2, 1], vertical_alignment="center")
        title.subheader(f"Grafik running time, kasus {shown_key[0].lower()}", anchor=False)
        log = scale.toggle("Skala logaritmik", value=True)
        st.altair_chart(time_chart(data.assign(waktu=data["ms"].map(ui.number, na_action="ignore")), log), width="stretch", theme=None)
    with st.container(key="kartu_tabel"):
        with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
            st.subheader("Tabel running time", anchor=False, width="content")
            st.download_button(
                "Unduh CSV", data.to_csv(index=False).encode("utf-8"),
                "running_time.csv", "text/csv",
            )
        _table(data)
        if data.loc[data["Algoritma"] == ALGO_NAIVE, "ms"].isna().any():
            st.caption("Rekursif dihentikan setelah 6 juta pemanggilan fungsi agar halaman tidak macet.")
