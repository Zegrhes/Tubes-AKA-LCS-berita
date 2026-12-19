import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from web.charts import make_recursion_calls_chart, make_state_visits_chart
from web.config import PALETTE
from web.empirical import build_recursion_visualization
from web.theme import page_header, style_axes


@st.cache_data(show_spinner=False)
def _cached_recursion_visualization() -> dict:
    return build_recursion_visualization()


def _theta_definition_chart():
    n = np.arange(1, 16)
    function = 3 * n**2 + 2 * n + 1
    lower = n**2
    upper = 6 * n**2

    fig, ax = plt.subplots(figsize=(8, 4), facecolor=PALETTE["background"])
    ax.plot(
        n,
        upper,
        "--",
        label="c₂·g(n) = 6n²  (batas atas → O)",
        color=PALETTE["amber"],
    )
    ax.plot(
        n,
        function,
        marker="o",
        markersize=4,
        label="T(n) = 3n² + 2n + 1  (Θ)",
        color=PALETTE["teal"],
    )
    ax.plot(
        n,
        lower,
        "--",
        label="c₁·g(n) = n²  (batas bawah → Ω)",
        color=PALETTE["blue"],
    )
    ax.fill_between(n, lower, upper, color=PALETTE["teal"], alpha=0.14)
    ax.set_xlabel("n")
    ax.set_ylabel("Operasi / waktu")
    ax.set_title("n² ≤ 3n² + 2n + 1 ≤ 6n² untuk n ≥ 1  ⇒  T(n) = Θ(n²)")
    ax.legend(fontsize=8)
    style_axes(ax)
    fig.tight_layout()
    return fig


def _growth_comparison_chart():
    length = np.arange(1, 15)
    polynomial = length.astype(float) ** 2
    exponential = 4.0**length
    polynomial_norm = polynomial / polynomial[9]
    exponential_norm = exponential / exponential[9]

    fig, ax = plt.subplots(figsize=(8, 4), facecolor=PALETTE["background"])
    ax.semilogy(
        length,
        polynomial_norm,
        marker="o",
        markersize=4,
        label="Iteratif / rekursif dengan memoisasi: Θ(n·m) ≈ n²",
        color=PALETTE["teal"],
    )
    ax.semilogy(
        length,
        exponential_norm,
        marker="^",
        markersize=4,
        label="Naive recursion: O(2^(n+m)) ≈ 4^L",
        color=PALETTE["amber"],
    )
    ax.set_xlabel("Panjang token L (dengan n = m = L)")
    ax.set_ylabel("Nilai relatif (skala log)")
    ax.set_title("Pertumbuhan polinomial vs eksponensial (dinormalisasi di L = 10)")
    ax.legend()
    style_axes(ax)
    fig.tight_layout()
    return fig


def _complexity_table() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "Algoritma": "Iteratif",
                "Terbaik": "Θ(n·m)",
                "Rata-rata": "Θ(n·m)",
                "Terburuk": "Θ(n·m)",
                "Big-O": "O(n·m)",
                "Θ": "Θ(n·m)",
                "Ω": "Ω(n·m)",
                "Spasi": "Θ(n·m) tabel; Θ(min(n,m)) rolling",
            },
            {
                "Algoritma": "Naive recursion",
                "Terbaik": "Ω(min(n,m))",
                "Rata-rata": "eksponensial",
                "Terburuk": "O(2^(n+m))",
                "Big-O": "O(2^(n+m))",
                "Θ": "Θ(2^(n+m)/√(n+m))",
                "Ω": "Ω(min(n,m))",
                "Spasi": "Θ(n+m) call stack",
            },
            {
                "Algoritma": "Rekursif dengan memoisasi",
                "Terbaik": "Θ(n·m)",
                "Rata-rata": "Θ(n·m)",
                "Terburuk": "Θ(n·m)",
                "Big-O": "O(n·m)",
                "Θ": "Θ(n·m)",
                "Ω": "Ω(n·m)",
                "Spasi": "Θ(n·m) memoisasi + Θ(n+m) stack",
            },
        ]
    )


def _show_chart(fig) -> None:
    st.pyplot(fig)
    plt.close(fig)


def render() -> None:
    page_header(
        "Notasi Big-O, Θ, dan Ω",
        "Definisi batas atas, batas bawah, dan batas ketat untuk kompleksitas waktu algoritma LCS.",
    )
    st.markdown(
        """
        - **Big-O `O(g(n))`**: batas atas. Ada `c > 0` dan `n₀` sehingga `0 ≤ T(n) ≤ c·g(n)` untuk semua `n ≥ n₀`.
        - **Big-Omega `Ω(g(n))`**: batas bawah. Ada `c > 0` dan `n₀` sehingga `0 ≤ c·g(n) ≤ T(n)` untuk semua `n ≥ n₀`.
        - **Big-Theta `Θ(g(n))`**: batas ketat. `T(n) = Θ(g(n))` jika `T(n) = O(g(n))` dan `T(n) = Ω(g(n))`.
        """
    )
    st.markdown("Untuk LCS dua barisan token dengan panjang `n` dan `m`:")
    st.dataframe(_complexity_table(), hide_index=True)
    st.caption(
        "Naive recursion: kasus terbaik terjadi saat semua token cocok berurutan; "
        "kasus terburuk saat token selalu berbeda sehingga pohon rekursi bercabang dua."
    )
    st.markdown(
        """
        **Rekurens naive recursion (kasus terburuk, token selalu berbeda):**

        `T(n, m) = T(n-1, m) + T(n, m-1) + Θ(1)`

        Pohon rekursi bercabang dua dengan kedalaman `n+m`, sehingga jumlah pemanggilan
        tumbuh secara eksponensial. Karena itu batas atasnya `O(2^(n+m))`, bukan polinomial.
        """
    )

    st.subheader("Batas bawah dan batas atas Θ")
    _show_chart(_theta_definition_chart())

    st.subheader("Pertumbuhan polinomial vs eksponensial")
    _show_chart(_growth_comparison_chart())

    st.subheader("Visualisasi naive recursion vs rekursif dengan memoisasi")
    st.markdown(
        "Kedua algoritma memakai recurrence yang sama, tetapi naive recursion tidak menyimpan "
        "hasil submasalah sehingga state `(i, j)` yang sama dihitung berulang kali. "
        "Rekursif dengan memoisasi menyimpan hasil setiap state di dictionary."
    )
    visualization = _cached_recursion_visualization()
    _show_chart(make_state_visits_chart(visualization))
    st.caption(
        f"Pada L = {visualization['heatmap_length']} token saling lepas, kedua algoritma "
        f"mengunjungi {visualization['unique_states']} state yang sama. Naive recursion "
        f"memanggil fungsi {visualization['naive_total']:,} kali dengan satu state dikunjungi "
        f"hingga {visualization['naive_max']:,} kali. Rekursif dengan memoisasi hanya memanggil fungsi "
        f"{visualization['memo_total']:,} kali karena state tersimpan dipakai ulang."
    )
    _show_chart(make_recursion_calls_chart(visualization["growth"]))
    st.caption(
        "Sumbu Y memakai skala log dan data dihitung dari jumlah pemanggilan fungsi aktual "
        "untuk L = 1 sampai 10 token. Naive recursion naik mendekati garis lurus eksponensial, "
        "sedangkan rekursif dengan memoisasi tumbuh jauh lebih lambat mengikuti kelas Θ(n·m)."
    )

    st.markdown(
        "Iteratif dan rekursif dengan memoisasi berada di kelas `Θ(n·m)`. Naive recursion hanya praktis "
        "untuk input sangat kecil karena pertumbuhannya `O(2^(n+m))`."
    )
    st.caption(
        "Perhitungan regresi untuk mencocokkan data benchmark dengan prediksi teori ini "
        "tersedia di halaman Benchmark & Grafik (bagian Uji empiris terhadap teori)."
    )
