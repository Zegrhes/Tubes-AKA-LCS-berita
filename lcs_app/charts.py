import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from lcs_app.config import ALGO_COLORS, ALGO_ITER, ALGO_MEMO, ALGO_NAIVE, PALETTE
from lcs_app.theme import style_axes

ALGORITHM_STYLES = {
    "Iteratif": {
        "color": PALETTE["teal"],
        "marker": "o",
        "linestyle": "-",
    },
    "Rekursif + Memo": {
        "color": PALETTE["amber"],
        "marker": "s",
        "linestyle": "--",
    },
    "Rekursif Naif": {
        "color": PALETTE["coral"],
        "marker": "^",
        "linestyle": ":",
    },
}
ALGO_LINE_STYLES = {
    ALGO_ITER: "-",
    ALGO_MEMO: "--",
    ALGO_NAIVE: ":",
}


def _figure(width: float, height: float):
    return plt.subplots(figsize=(width, height), facecolor=PALETTE["background"])


def make_timing_chart(rows: list[dict], title: str = "Perbandingan Running Time"):
    """Dot/lollipop horizontal dengan sumbu waktu log agar rentang ekstrem tetap terbaca."""
    valid_rows = [row for row in rows if row["time_ms"] is not None]
    height = max(2.4, 0.75 * len(valid_rows) + 1.4)
    fig, ax = _figure(8.2, height)

    if not valid_rows:
        ax.text(0.5, 0.5, "Tidak ada data waktu", ha="center", va="center")
        ax.axis("off")
        return fig

    labels = [row["algo"] for row in valid_rows]
    values = [max(row["time_ms"], 1e-6) for row in valid_rows]
    positions = list(range(len(valid_rows)))
    colors = [ALGO_COLORS.get(algo, PALETTE["blue"]) for algo in labels]
    minimum = min(values)

    for position, value, color in zip(positions, values, colors):
        ax.hlines(
            position, minimum / 2.5, value, color=color, linewidth=2.0, alpha=0.75
        )
        ax.plot(value, position, marker="o", markersize=7.5, color=color)

    for position, value in zip(positions, values):
        ax.annotate(
            f"{value:.4g} ms",
            xy=(value, position),
            xytext=(8, 0),
            textcoords="offset points",
            va="center",
            fontsize=8.5,
            color=PALETTE["text"],
        )

    ax.set_xscale("log")
    ax.set_xlim(minimum / 3, max(values) * 3.5)
    ax.set_yticks(positions, labels)
    ax.invert_yaxis()
    ax.set_xlabel("Waktu komputasi (ms, skala log)")
    ax.set_title(title, loc="left")
    style_axes(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    return fig


def make_time_lapse_chart(rows: list[dict]):
    fig, ax = _figure(9, 3.9)
    for row in rows:
        checkpoints = row["_checkpoints"]
        xs = [checkpoint["judul_dianalisis"] for checkpoint in checkpoints]
        ys = [checkpoint["waktu_kumulatif_ms"] for checkpoint in checkpoints]
        algorithm = row["Algoritma"]
        color = ALGO_COLORS.get(algorithm, PALETTE["blue"])
        ax.plot(
            xs,
            ys,
            linewidth=1.9,
            linestyle=ALGO_LINE_STYLES.get(algorithm, "-"),
            color=color,
            label=algorithm,
        )
        if xs:
            ax.plot(xs[-1], ys[-1], marker="o", markersize=4.8, color=color)
    ax.set_ylim(bottom=0)
    ax.set_xlabel("Jumlah judul yang sudah dianalisis")
    ax.set_ylabel("Waktu komputasi kumulatif (ms)")
    ax.set_title("Time Lapse Pemindaian", loc="left")
    ax.legend()
    style_axes(ax)
    fig.tight_layout()
    return fig


def _plot_algorithm_series(ax, x, df: pd.DataFrame) -> None:
    series = [
        ("Iteratif", "Iteratif (ms)", "Iteratif"),
        ("Rekursif + Memo", "Rekursif Memo (ms)", "Rekursif + Memo"),
    ]
    for label, column, style_key in series:
        style = ALGORITHM_STYLES[style_key]
        values = df[column].to_numpy(dtype=float)
        ax.plot(
            x,
            values,
            color=style["color"],
            marker=style["marker"],
            linestyle=style["linestyle"],
            markersize=4.5,
            linewidth=1.8,
            label=label,
        )


def _plot_naive_length_series(ax, df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    naive = pd.to_numeric(df["Rekursif Naif (ms)"], errors="coerce")
    mask = naive.notna().to_numpy()
    naive_x = df["Ukuran (token)"].to_numpy(dtype=float)[mask]
    naive_y = naive.to_numpy(dtype=float)[mask]
    if len(naive_x):
        style = ALGORITHM_STYLES["Rekursif Naif"]
        ax.plot(
            naive_x,
            naive_y,
            color=style["color"],
            marker=style["marker"],
            linestyle=style["linestyle"],
            markersize=5,
            linewidth=1.8,
            label="Rekursif Naif",
        )
    return naive_x, naive_y


def make_length_chart(df: pd.DataFrame, scale: str):
    """Grafik benchmark panjang: 'linear', 'log', atau 'loglog' (dengan overlay teori)."""
    x = df["Ukuran (token)"].to_numpy(dtype=float)
    fig, ax = _figure(9.5, 4.2)

    if scale == "linear":
        _plot_algorithm_series(ax, x, df)
        _plot_naive_length_series(ax, df)
        ax.set_xlabel("Panjang judul (token)")
        ax.set_ylabel("Waktu komputasi (ms)")
        ax.set_title("Running Time vs Panjang Judul (skala linear)", loc="left")
    elif scale == "log":
        _plot_algorithm_series(ax, x, df)
        _plot_naive_length_series(ax, df)
        ax.set_yscale("log")
        ax.set_xlabel("Panjang judul (token)")
        ax.set_ylabel("Waktu komputasi (ms, skala log)")
        ax.set_title("Running Time vs Panjang Judul (skala log)", loc="left")
    else:
        ax.set_xscale("log")
        ax.set_yscale("log")
        _plot_algorithm_series(ax, x, df)
        naive_x, naive_y = _plot_naive_length_series(ax, df)
        iterative = df["Iteratif (ms)"].to_numpy(dtype=float)
        if x[-1] > 0 and iterative[-1] > 0:
            coefficient = iterative[-1] / (x[-1] ** 2)
            ax.plot(
                x,
                coefficient * x**2,
                "--",
                color=PALETTE["muted"],
                alpha=0.8,
                label="c·n² (teori Θ(n·m))",
            )
        if len(naive_x) and naive_y[-1] > 0:
            coefficient = naive_y[-1] / (4 ** naive_x[-1])
            grid = np.arange(1, int(naive_x[-1]) + 1)
            ax.plot(
                grid,
                coefficient * (4.0**grid),
                ":",
                color=PALETTE["coral"],
                alpha=0.85,
                label="c·4^L ≈ c·2^(n+m) (teori)",
            )
        ax.set_xlabel("Panjang judul (token, log)")
        ax.set_ylabel("Waktu komputasi (ms, log)")
        ax.set_title("Log-Log + Overlay Kurva Teori", loc="left")

    ax.legend()
    style_axes(ax)
    fig.tight_layout()
    return fig


def make_scan_chart(df: pd.DataFrame, scale: str):
    """Grafik benchmark pemindaian: 'linear', 'log', atau 'loglog'."""
    x = df["Jumlah Judul (N)"].to_numpy(dtype=float)
    iterative = df["Iteratif (ms)"].to_numpy(dtype=float)
    fig, ax = _figure(9.5, 4.2)

    if scale == "loglog":
        ax.set_xscale("log")
        ax.set_yscale("log")
    elif scale == "log":
        ax.set_yscale("log")

    for label, column, style_key in [
        ("Iteratif", "Iteratif (ms)", "Iteratif"),
        ("Rekursif + Memo", "Rekursif Memo (ms)", "Rekursif + Memo"),
    ]:
        style = ALGORITHM_STYLES[style_key]
        ax.plot(
            x,
            df[column].to_numpy(dtype=float),
            color=style["color"],
            marker=style["marker"],
            linestyle=style["linestyle"],
            markersize=4.8,
            linewidth=1.8,
            label=label,
        )

    if scale == "loglog" and x[-1] > 0 and iterative[-1] > 0:
        coefficient = iterative[-1] / x[-1]
        ax.plot(
            x,
            coefficient * x,
            "--",
            color=PALETTE["muted"],
            alpha=0.8,
            label="c·N (teori O(N·n·m))",
        )

    if scale == "linear":
        title = "Total Running Time vs Jumlah Judul (skala linear)"
        y_label = "Total waktu komputasi (ms)"
        x_label = "Jumlah judul dipindai (N)"
    elif scale == "log":
        title = "Total Running Time vs Jumlah Judul (skala log)"
        y_label = "Total waktu komputasi (ms, skala log)"
        x_label = "Jumlah judul dipindai (N)"
    else:
        title = "Log-Log: pertumbuhan linear terhadap N"
        y_label = "Total waktu komputasi (ms, log)"
        x_label = "Jumlah judul dipindai (N, log)"

    ax.set_title(title, loc="left")
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.legend()
    style_axes(ax)
    fig.tight_layout()
    return fig
