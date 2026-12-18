import os

import matplotlib.pyplot as plt
import streamlit as st

from lcs_app.config import BASE_DIR, PALETTE

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.size": 10,
        "axes.titlesize": 11.5,
        "axes.titleweight": "semibold",
        "axes.labelsize": 10,
        "legend.fontsize": 8.8,
        "figure.facecolor": PALETTE["background"],
        "axes.facecolor": PALETTE["background"],
        "savefig.facecolor": PALETTE["background"],
        "text.color": PALETTE["text"],
        "axes.labelcolor": PALETTE["muted"],
        "axes.titlecolor": PALETTE["text"],
        "xtick.color": PALETTE["muted"],
        "ytick.color": PALETTE["muted"],
        "axes.edgecolor": PALETTE["grid"],
        "grid.color": PALETTE["grid"],
        "legend.facecolor": PALETTE["surface"],
        "legend.edgecolor": PALETTE["grid"],
    }
)

STYLE_PATH = os.path.join(BASE_DIR, "assets", "style.css")


def inject_css() -> None:
    with open(STYLE_PATH, encoding="utf-8") as style_file:
        st.markdown(style_file.read(), unsafe_allow_html=True)


def page_header(kicker: str, title: str, lede: str = "") -> None:
    st.markdown(f'<div class="page-kicker">{kicker}</div>', unsafe_allow_html=True)
    st.title(title)
    if lede:
        st.markdown(f'<p class="page-lede">{lede}</p>', unsafe_allow_html=True)


def style_axes(ax) -> None:
    ax.set_facecolor(PALETTE["background"])
    ax.grid(True, color=PALETTE["grid"], linewidth=0.7, alpha=0.9)
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color(PALETTE["grid"])
    ax.tick_params(colors=PALETTE["muted"], labelsize=8.5)
    if ax.get_legend() is not None:
        frame = ax.get_legend().get_frame()
        frame.set_facecolor(PALETTE["surface"])
        frame.set_edgecolor(PALETTE["grid"])
        for text in ax.get_legend().get_texts():
            text.set_color(PALETTE["text"])
