import inspect

import streamlit as st

from algoritma import lcs as lc
from web import ui
from web.config import ALGO_ITER, ALGO_MEMO, ALGO_NAIVE


def render() -> None:
    ui.header("Kompleksitas waktu", "Operasi dasar: perbandingan dua kata. Ukuran input: n dan m kata.")
    with st.container(key="kartu_kelas"):
        ui.table(
            ["Algoritma", "Kasus terbaik", "Kasus rata-rata", "Kasus terburuk", "Memori"],
            [
                [ALGO_ITER, "Θ(n·m)", "Θ(n·m)", "Θ(n·m)", "Θ(min(n,m))"],
                [ALGO_NAIVE, "Θ(min(n,m))", "eksponensial", "Θ(C(n+m, n))", "O(n+m)"],
                [ALGO_MEMO, "Θ(min(n,m))", "Θ(n·m)", "Θ(n·m)", "O(n·m)"],
            ],
        )
    with st.container(key="kartu_rumus"):
        st.subheader("Relasi rekurensi", anchor=False)
        st.latex(r"""L(i,j)=\begin{cases}0 & i=0 \text{ atau } j=0\\
L(i-1,j-1)+1 & A_i=B_j\\
\max(L(i-1,j),\,L(i,j-1)) & A_i\neq B_j\end{cases}""")
        st.markdown("Banyaknya perbandingan versi rekursif pada kasus terburuk:")
        st.latex(r"C(n,m)=C(n-1,m)+C(n,m-1)+1=\binom{n+m}{n}-1")
    with st.container(key="kartu_kode"):
        st.subheader("Kode algoritma", anchor=False)
        functions = [lc.lcs_iterative, lc.lcs_recursive_naive, lc.lcs_recursive_memo]
        for tab, function in zip(st.tabs([ALGO_ITER, ALGO_NAIVE, ALGO_MEMO]), functions):
            tab.code(inspect.getsource(function), language="python")
