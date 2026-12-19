from html import escape

import pandas as pd
import streamlit as st

from algoritma import lcs as lc
from web import ui
from web.benchmark import measure
from web.config import ALGOS

FIRST = "Harga Emas Antam Naik Rp 7.000"
SECOND = "Harga Emas Antam Naik Rp 4.000"


def _words(tokens: tuple, matched: list) -> str:
    chips, k = [], 0
    for token in tokens:
        same = k < len(matched) and token == matched[k]
        k += same
        delay = f' style="animation-delay:{k * 30}ms"' if same else ""
        chips.append(f'<span class="{"sama" if same else ""}"{delay}>{escape(token)}</span>')
    return f'<div class="kata">{"".join(chips)}</div>'


def _dp_table(a: tuple, b: tuple, grid: list) -> None:
    marks, i, j = {}, len(a), len(b)
    while i and j:
        if a[i - 1] == b[j - 1]:
            marks[i, j + 1] = "sama"
            i, j = i - 1, j - 1
        else:
            marks[i, j + 1] = "jalur"
            if grid[i - 1][j] >= grid[i][j - 1]:
                i -= 1
            else:
                j -= 1
    ui.table(["", "-", *b], [[w, *row] for w, row in zip(["-", *a], grid)], "lcs", marks)


def render(df: pd.DataFrame) -> None:
    ui.header("Seberapa mirip dua judul ini?")
    with st.container(key="kartu_judul"):
        left, right = st.columns(2, gap="large")
        with left:
            title_a = ui.title_picker("judul pertama", "a", df, "harga emas antam naik", FIRST)
        with right:
            title_b = ui.title_picker("judul kedua", "b", df, "harga emas antam naik", SECOND)
        algos = st.pills("Algoritma", ALGOS, selection_mode="multi", default=ALGOS)

    if not (title_a and title_b):
        st.warning("Tidak ada judul yang cocok. Ganti kata kuncinya.")
        return
    a, b = lc.tokenize(title_a), lc.tokenize(title_b)
    length, matched, grid = lc.lcs_table(a, b)

    cards = [(
        "Skor kemiripan", ui.number(lc.similarity(length, a, b) * 100), "%",
        f"{length} dari {max(len(a), len(b))} kata sama dan berurutan",
    )]
    for algo in ALGOS:
        if algo not in algos:
            continue
        try:
            ms, _, calls = measure(algo, a, b)
            unit = "perbandingan" if algo == ALGOS[0] else "pemanggilan fungsi"
            cards.append((algo, ui.number(ms), "ms", f"{ui.count(calls)} {unit}"))
        except lc.CallLimitExceeded:
            cards.append((algo, "-", "", "Dihentikan setelah 6 juta pemanggilan fungsi"))
    ui.stat_cards(cards)

    with st.container(key="kartu_kata"):
        st.subheader("Kata yang sama", anchor=False)
        st.html(_words(a, matched) + _words(b, matched))
    with st.container(key="kartu_dp"):
        st.subheader("Tabel LCS", anchor=False)
        _dp_table(a, b, grid)
