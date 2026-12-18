import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from lcs_app.config import ALGO_COLORS, PALETTE
from lcs_app.theme import style_axes


def make_timing_bar_chart(rows: list[dict], title: str = "Perbandingan Running Time"):
    valid = [r for r in rows if r["time_ms"] is not None]
    fig, ax = plt.subplots(figsize=(8, 3.5))
    if valid:
        labels = [r["algo"] for r in valid]
        values = [r["time_ms"] for r in valid]
        colors = [PALETTE["teal"], PALETTE["rust"], PALETTE["slate"], PALETTE["gold"]]
        bars = ax.bar(labels, values, color=colors[: len(valid)], width=0.55)
        ax.set_yscale("log")
        ax.set_ylabel("Waktu (ms, skala log)")
        ax.set_title(title)
        for bar, value in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                value,
                f"{value:.4g} ms",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color=PALETTE["ink"],
            )
    style_axes(ax)
    fig.tight_layout()
    return fig


def make_length_bench_charts(df: pd.DataFrame):
    x = df["Ukuran (token)"].to_numpy(dtype=float)
    iter_t = df["Iteratif (ms)"].to_numpy(dtype=float)
    memo_t = df["Rekursif Memo (ms)"].to_numpy(dtype=float)
    naive_col = pd.to_numeric(df["Rekursif Naif (ms)"], errors="coerce")
    naive_mask = naive_col.notna().to_numpy()
    naive_x = x[naive_mask]
    naive_t = naive_col.to_numpy(dtype=float)[naive_mask]

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5), facecolor=PALETTE["paper"])

    ax = axes[0]
    ax.plot(
        x,
        iter_t,
        marker="o",
        linewidth=1.8,
        markersize=4,
        label="Iteratif",
        color=PALETTE["teal"],
    )
    ax.plot(
        x,
        memo_t,
        marker="s",
        linewidth=1.8,
        markersize=4,
        label="Rekursif + Memo",
        color=PALETTE["rust"],
    )
    if len(naive_x):
        ax.plot(
            naive_x,
            naive_t,
            marker="^",
            linewidth=1.8,
            markersize=4,
            label="Rekursif Naif",
            color=PALETTE["slate"],
        )
    ax.set_title("Running Time (linear)")
    ax.set_xlabel("Panjang judul (token)")
    ax.set_ylabel("Waktu (ms)")
    ax.legend()
    style_axes(ax)

    ax = axes[1]
    ax.plot(
        x,
        iter_t,
        marker="o",
        linewidth=1.8,
        markersize=4,
        label="Iteratif",
        color=PALETTE["teal"],
    )
    ax.plot(
        x,
        memo_t,
        marker="s",
        linewidth=1.8,
        markersize=4,
        label="Rekursif + Memo",
        color=PALETTE["rust"],
    )
    if len(naive_x):
        ax.plot(
            naive_x,
            naive_t,
            marker="^",
            linewidth=1.8,
            markersize=4,
            label="Rekursif Naif",
            color=PALETTE["slate"],
        )
    ax.set_yscale("log")
    ax.set_title("Running Time (skala log)")
    ax.set_xlabel("Panjang judul (token)")
    ax.set_ylabel("Waktu (ms, log)")
    ax.legend()
    style_axes(ax)

    ax = axes[2]
    ax.loglog(
        x,
        iter_t,
        marker="o",
        linewidth=1.8,
        markersize=4,
        label="Iteratif",
        color=PALETTE["teal"],
    )
    ax.loglog(
        x,
        memo_t,
        marker="s",
        linewidth=1.8,
        markersize=4,
        label="Rekursif + Memo",
        color=PALETTE["rust"],
    )
    if len(naive_x):
        ax.loglog(
            naive_x,
            naive_t,
            marker="^",
            linewidth=1.8,
            markersize=4,
            label="Rekursif Naif",
            color=PALETTE["slate"],
        )
    if x[-1] > 0 and iter_t[-1] > 0:
        c_iter = iter_t[-1] / (x[-1] ** 2)
        ax.loglog(
            x,
            c_iter * x**2,
            "--",
            color=PALETTE["teal"],
            alpha=0.65,
            label="c·n² (teori)",
        )
    if len(naive_x) and naive_t[-1] > 0:
        c_naive = naive_t[-1] / (4 ** naive_x[-1])
        naive_grid = np.arange(1, int(naive_x[-1]) + 1)
        ax.loglog(
            naive_grid,
            c_naive * (4.0**naive_grid),
            "--",
            color=PALETTE["slate"],
            alpha=0.65,
            label="c·4^L ≈ c·2^(n+m) (teori)",
        )
    ax.set_title("Log-Log + Overlay Teori")
    ax.set_xlabel("Panjang token (log)")
    ax.set_ylabel("Waktu ms (log)")
    ax.legend(fontsize=7.5)
    style_axes(ax)

    fig.tight_layout()
    return fig


def make_scan_bench_charts(df: pd.DataFrame):
    x = df["Jumlah Judul (N)"].to_numpy(dtype=float)
    iter_t = df["Iteratif (ms)"].to_numpy(dtype=float)
    memo_t = df["Rekursif Memo (ms)"].to_numpy(dtype=float)

    fig, axes = plt.subplots(1, 3, figsize=(16, 4.5), facecolor=PALETTE["paper"])

    ax = axes[0]
    ax.plot(
        x,
        iter_t,
        marker="o",
        linewidth=1.8,
        markersize=4,
        label="Iteratif",
        color=PALETTE["teal"],
    )
    ax.plot(
        x,
        memo_t,
        marker="s",
        linewidth=1.8,
        markersize=4,
        label="Rekursif + Memo",
        color=PALETTE["rust"],
    )
    ax.set_title("Total Running Time vs Jumlah Judul")
    ax.set_xlabel("Jumlah judul dipindai (N)")
    ax.set_ylabel("Waktu total (ms)")
    ax.legend()
    style_axes(ax)

    ax = axes[1]
    ax.plot(
        x,
        iter_t,
        marker="o",
        linewidth=1.8,
        markersize=4,
        label="Iteratif",
        color=PALETTE["teal"],
    )
    ax.plot(
        x,
        memo_t,
        marker="s",
        linewidth=1.8,
        markersize=4,
        label="Rekursif + Memo",
        color=PALETTE["rust"],
    )
    ax.set_yscale("log")
    ax.set_title("Running Time (skala log)")
    ax.set_xlabel("Jumlah judul dipindai (N)")
    ax.set_ylabel("Waktu total (ms, log)")
    ax.legend()
    style_axes(ax)

    ax = axes[2]
    ax.loglog(
        x,
        iter_t,
        marker="o",
        linewidth=1.8,
        markersize=4,
        label="Iteratif",
        color=PALETTE["teal"],
    )
    ax.loglog(
        x,
        memo_t,
        marker="s",
        linewidth=1.8,
        markersize=4,
        label="Rekursif + Memo",
        color=PALETTE["rust"],
    )
    if x[-1] > 0 and iter_t[-1] > 0:
        c_iter = iter_t[-1] / x[-1]
        ax.loglog(
            x,
            c_iter * x,
            "--",
            color=PALETTE["teal"],
            alpha=0.65,
            label="c·N (teori O(N·n·m))",
        )
    ax.set_title("Log-Log: linear terhadap N")
    ax.set_xlabel("Jumlah judul (log)")
    ax.set_ylabel("Waktu total ms (log)")
    ax.legend(fontsize=7.5)
    style_axes(ax)

    fig.tight_layout()
    return fig


def make_time_lapse_chart(rows: list[dict]):
    fig, ax = plt.subplots(figsize=(9, 3.8), facecolor=PALETTE["paper"])
    for row in rows:
        checkpoints = row["_checkpoints"]
        xs = [c["judul_dianalisis"] for c in checkpoints]
        ys = [c["waktu_kumulatif_ms"] for c in checkpoints]
        color = ALGO_COLORS.get(row["Algoritma"], PALETTE["gold"])
        ax.plot(xs, ys, linewidth=1.9, label=row["Algoritma"], color=color)
        if xs:
            ax.plot(xs[-1], ys[-1], marker="o", markersize=4.5, color=color)
    ax.set_xlabel("Jumlah judul yang sudah dianalisis")
    ax.set_ylabel("Waktu kumulatif (ms)")
    ax.set_title("Time Lapse Pemindaian")
    ax.legend()
    style_axes(ax)
    fig.tight_layout()
    return fig
