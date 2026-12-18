import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from lcs_app.config import PALETTE
from lcs_app.theme import page_header, style_axes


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
        label="Iteratif / memo: Θ(n·m) ≈ n²",
        color=PALETTE["teal"],
    )
    ax.semilogy(
        length,
        exponential_norm,
        marker="^",
        markersize=4,
        label="Rekursif naif: O(2^(n+m)) ≈ 4^L",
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
                "Algoritma": "Iteratif (DP bottom-up)",
                "Best": "Θ(n·m)",
                "Average": "Θ(n·m)",
                "Worst": "Θ(n·m)",
                "Big-O": "O(n·m)",
                "Θ": "Θ(n·m)",
                "Ω": "Ω(n·m)",
                "Spasi": "Θ(n·m) tabel; Θ(min(n,m)) rolling",
            },
            {
                "Algoritma": "Rekursif naif",
                "Best": "Ω(min(n,m))",
                "Average": "eksponensial",
                "Worst": "O(2^(n+m))",
                "Big-O": "O(2^(n+m))",
                "Θ": "Θ(2^(n+m)/√(n+m))",
                "Ω": "Ω(min(n,m))",
                "Spasi": "Θ(n+m) call stack",
            },
            {
                "Algoritma": "Rekursif + memo",
                "Best": "Θ(n·m)",
                "Average": "Θ(n·m)",
                "Worst": "Θ(n·m)",
                "Big-O": "O(n·m)",
                "Θ": "Θ(n·m)",
                "Ω": "Ω(n·m)",
                "Spasi": "Θ(n·m) memo + Θ(n+m) stack",
            },
        ]
    )


def _show_chart(fig) -> None:
    st.pyplot(fig)
    plt.close(fig)


def render() -> None:
    page_header(
        "Landasan Teori",
        "Big-O, Big-Theta, dan Big-Omega",
        "Perbandingan kelas kompleksitas waktu algoritma LCS iteratif dan rekursif.",
    )
    st.markdown(
        """
        Untuk fungsi waktu `T(n)` dan fungsi pembanding `g(n)`:

        - **Big-O `O(g(n))`** — batas atas: ada `c > 0` dan `n₀` sehingga `0 ≤ T(n) ≤ c·g(n)` untuk semua `n ≥ n₀`.
        - **Big-Omega `Ω(g(n))`** — batas bawah: ada `c > 0` dan `n₀` sehingga `0 ≤ c·g(n) ≤ T(n)` untuk semua `n ≥ n₀`.
        - **Big-Theta `Θ(g(n))`** — batas ketat: `T(n) = Θ(g(n))` jika sekaligus `O(g(n))` dan `Ω(g(n))`.

        Untuk LCS dua barisan token dengan panjang `n` dan `m`:
        """
    )
    st.dataframe(_complexity_table(), hide_index=True)
    st.caption(
        "Rekursif naif: kasus terbaik terjadi saat semua token cocok berurutan; "
        "kasus terburuk saat token selalu berbeda sehingga pohon rekursi bercabang dua."
    )
    st.markdown(
        """
        **Recurrence rekursif naif (kasus terburuk, token selalu berbeda):**

        `T(n, m) = T(n-1, m) + T(n, m-1) + Θ(1)`

        Pohon rekursi bercabang dua dengan kedalaman `n+m`, sehingga jumlah pemanggilan
        tumbuh secara eksponensial. Karena itu batas atasnya `O(2^(n+m))`, bukan polinomial.
        """
    )

    st.markdown("---")
    st.subheader("Grafik 1 — Definisi Θ: batas bawah dan batas atas")
    _show_chart(_theta_definition_chart())

    st.subheader("Grafik 2 — Polinomial Θ(n·m) vs Eksponensial O(2^(n+m))")
    _show_chart(_growth_comparison_chart())

    st.markdown(
        """
        **Kesimpulan efisiensi.** Algoritma iteratif adalah pilihan tepat untuk LCS karena
        `Θ(n·m)` pada semua kasus. Rekursif naif tidak efisien untuk input besar karena
        eksponensial, meskipun sederhana untuk input sangat kecil. Rekursif + memoization
        mencapai kelas kompleksitas yang sama dengan iteratif (`Θ(n·m)`) dengan overhead
        konstanta dan stack yang lebih besar.
        """
    )
