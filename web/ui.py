import os
from html import escape

import pandas as pd
import streamlit as st

from web.config import ALGO_COLORS, ALGO_NAIVE, ASSETS_DIR


def inject_css() -> None:
    with open(os.path.join(ASSETS_DIR, "style.css"), encoding="utf-8") as file:
        st.html(file.read())


def header(title: str, note: str = "") -> None:
    paragraph = f"<p>{note}</p>" if note else ""
    st.html(f'<div class="judul"><h1>{title}</h1>{paragraph}</div>')


def number(value: float) -> str:
    """Angka gaya Indonesia, makin kecil makin banyak desimalnya."""
    digits = 4 if value < 1 else 2 if value < 100 else 0
    return f"{value:,.{digits}f}".translate(str.maketrans(",.", ".,"))


def count(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def _label(text: str) -> str:
    if text not in ALGO_COLORS:
        return f"<span>{text}</span>"
    # putih di atas jingga kurang terbaca
    ink = "#1B1C19" if text == ALGO_NAIVE else "#FFFFFF"
    return f'<span class="algo" style="background:{ALGO_COLORS[text]};color:{ink}">{text}</span>'


def stat_cards(cards: list[tuple[str, str, str, str]]) -> None:
    """Tiap kartu berisi (label, angka, satuan, keterangan). Kartu pertama ditonjolkan."""
    html = "".join(
        f'<div class="{"utama" if i == 0 else ""}">{_label(label)}'
        f"<b>{value}<i>{unit}</i></b><span>{note}</span></div>"
        for i, (label, value, unit, note) in enumerate(cards)
    )
    st.html(f'<div class="angka">{html}</div>')


def table(columns: list[str], rows: list[list[str]], classes: str = "", marks=None) -> None:
    marks = marks or {}
    head = "".join(f"<th>{escape(column)}</th>" for column in columns)
    body = "".join(
        "<tr>"
        + "".join(
            f'<td class="{marks.get((i, j), "")}">{escape(str(cell))}</td>'
            for j, cell in enumerate(row)
        )
        + "</tr>"
        for i, row in enumerate(rows)
    )
    st.html(
        f'<div class="gulung"><table class="rapi {classes}">'
        f"<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>"
    )


def title_picker(label: str, key: str, df: pd.DataFrame, keyword: str, default: str) -> str:
    keyword = st.text_input(f"Kata kunci {label}", keyword, key=f"{key}_kw").strip()
    found = df.loc[df["title"].str.contains(keyword, case=False, regex=False), "title"]
    options = found.head(200).tolist()
    index = options.index(default) if default in options else 0
    return st.selectbox(
        label.capitalize(), options, index=index if options else None,
        key=f"{key}_pick", placeholder="Tidak ada judul yang cocok",
    )
