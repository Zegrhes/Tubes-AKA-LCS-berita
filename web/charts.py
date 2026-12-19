import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, LogNorm

from web.config import ALGO_COLORS, ALGO_ITER, ALGO_MEMO, ALGO_NAIVE, PALETTE
from web.theme import style_axes

ALGORITHM_STYLES = {
    "Iteratif": {
        "color": PALETTE["teal"],
        "marker": "o",
        "linestyle": "-",
    },
    "Rekursif dengan memoisasi": {
        "color": PALETTE["amber"],
        "marker": "s",
        "linestyle": "--",
    },
    "Naive Recursion": {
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
    """Grafik batang waktu komputasi; sumbu Y log karena rentang waktu bisa ekstrem."""
    valid_rows = [row for row in rows if row["time_ms"] is not None]
    fig, ax = _figure(8.2, 3.8)

    if not valid_rows:
        ax.text(0.5, 0.5, "Tidak ada data waktu", ha="center", va="center")
        ax.axis("off")
        return fig

    labels = [row["algo"] for row in valid_rows]
    values = [max(row["time_ms"], 1e-6) for row in valid_rows]
    colors = [ALGO_COLORS.get(row["algo"], PALETTE["blue"]) for row in valid_rows]

    bars = ax.bar(labels, values, color=colors, width=0.55)
    ax.set_yscale("log")
    ax.set_ylim(min(values) / 4, max(values) * 6)
    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value * 1.15,
            f"{value:.4g} ms",
            ha="center",
            va="bottom",
            fontsize=8.5,
            color=PALETTE["text"],
        )

    ax.set_ylabel("Waktu komputasi (ms, skala log)")
    ax.set_title(title, loc="left")
    style_axes(ax)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    return fig


def make_recursion_calls_chart(growth_df: pd.DataFrame):
    fig, ax = _figure(9.5, 4)
    x = growth_df["Panjang (L)"].to_numpy(dtype=float)
    for label, column, style_key in [
        ("Naive Recursion", "Naive Recursion", "Naive Recursion"),
        ("Rekursif dengan memoisasi", "Rekursif dengan memoisasi", "Rekursif dengan memoisasi"),
    ]:
        style = ALGORITHM_STYLES[style_key]
        y = growth_df[column].to_numpy(dtype=float)
        ax.plot(
            x,
            y,
            color=style["color"],
            marker=style["marker"],
            linestyle=style["linestyle"],
            markersize=5,
            linewidth=1.9,
            label=label,
        )
        ax.annotate(
            f"{int(y[-1]):,}",
            (x[-1], y[-1]),
            xytext=(6, 4),
            textcoords="offset points",
            fontsize=8.5,
            color=style["color"],
        )
    ax.set_yscale("log")
    ax.set_xticks(x)
    ax.set_xlim(x.min() - 0.4, x.max() + 1.0)
    ax.set_xlabel("Panjang token tiap judul L (n = m = L)")
    ax.set_ylabel("Jumlah pemanggilan fungsi (skala log)")
    ax.set_title(
        "Pertumbuhan panggilan fungsi: naive recursion O(2^(n+m)) vs rekursif dengan memoisasi Θ(n·m)", loc="left"
    )
    ax.legend()
    style_axes(ax)
    fig.tight_layout()
    return fig


def make_state_visits_chart(visualization: dict):
    length = visualization["heatmap_length"]
    panels = [
        (
            "Naive Recursion",
            visualization["naive_visits"],
            (
                f"{visualization['naive_total']:,} panggilan, "
                f"maks {visualization['naive_max']:,}x per state"
            ),
            ALGO_COLORS[ALGO_NAIVE],
            "naive_visits",
        ),
        (
            "Rekursif dengan memoisasi",
            visualization["memo_visits"],
            (
                f"{visualization['memo_total']:,} panggilan, "
                f"maks {visualization['memo_max']}x per state"
            ),
            ALGO_COLORS[ALGO_MEMO],
            "memo_visits",
        ),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.3), facecolor=PALETTE["background"])
    for ax, (title, matrix, subtitle, color, cmap_name) in zip(
        axes, panels, strict=True
    ):
        max_value = max(1, int(matrix.max()))
        masked = np.ma.masked_where(matrix == 0, matrix)
        cmap = LinearSegmentedColormap.from_list(
            cmap_name, [PALETTE["background"], color]
        )
        cmap.set_bad(PALETTE["surface"])
        image = ax.imshow(
            masked,
            origin="lower",
            cmap=cmap,
            norm=LogNorm(vmin=1, vmax=max_value),
            interpolation="nearest",
        )
        ticks = list(range(length + 1))
        ax.set_xticks(ticks)
        ax.set_yticks(ticks)
        ax.set_xlabel("Posisi token judul B (j)")
        ax.set_ylabel("Posisi token judul A (i)")
        ax.set_title(f"{title}\n{subtitle}", loc="left", fontsize=10)
        for i in range(length + 1):
            for j in range(length + 1):
                value = int(matrix[i, j])
                if value == 0:
                    ax.text(
                        j,
                        i,
                        "0",
                        ha="center",
                        va="center",
                        fontsize=7,
                        color=PALETTE["muted"],
                    )
                    continue
                intensity = np.log(value) / np.log(max_value) if max_value > 1 else 1.0
                ax.text(
                    j,
                    i,
                    f"{value:,}",
                    ha="center",
                    va="center",
                    fontsize=6.6 if value >= 1000 else 7.3,
                    color="white" if intensity > 0.58 else PALETTE["text"],
                )
        style_axes(ax)
        ax.grid(False)
        colorbar = fig.colorbar(image, ax=ax, fraction=0.046, pad=0.04)
        colorbar.outline.set_visible(False)
        colorbar.ax.tick_params(labelsize=7.5, colors=PALETTE["muted"])
        colorbar.set_label(
            "Kunjungan per state (log)", fontsize=8, color=PALETTE["muted"]
        )
    fig.suptitle(
        f"Frekuensi kunjungan state DP untuk L = {length} token (kasus terburuk)",
        x=0.012,
        ha="left",
        fontsize=11.5,
        fontweight="semibold",
        color=PALETTE["text"],
    )
    fig.tight_layout(rect=(0, 0, 1, 0.93))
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
        ("Rekursif dengan memoisasi", "Rekursif dengan memoisasi (ms)", "Rekursif dengan memoisasi"),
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
    naive = pd.to_numeric(df["Naive Recursion (ms)"], errors="coerce")
    mask = naive.notna().to_numpy()
    naive_x = df["Ukuran (token)"].to_numpy(dtype=float)[mask]
    naive_y = naive.to_numpy(dtype=float)[mask]
    if len(naive_x):
        style = ALGORITHM_STYLES["Naive Recursion"]
        ax.plot(
            naive_x,
            naive_y,
            color=style["color"],
            marker=style["marker"],
            linestyle=style["linestyle"],
            markersize=5,
            linewidth=1.8,
            label="Naive Recursion",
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
        ("Rekursif dengan memoisasi", "Rekursif dengan memoisasi (ms)", "Rekursif dengan memoisasi"),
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
