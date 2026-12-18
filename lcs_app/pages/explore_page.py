import html
import json
import os

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from lcs_app.config import LCS_RESULTS_PATH, PALETTE
from lcs_app.theme import page_header, style_axes


def render(df: pd.DataFrame) -> None:
    page_header(
        "Data & Eksperimen",
        "Eksplorasi Dataset",
        "Ringkasan Indonesian News Title Dataset dan hasil eksperimen dari notebook analisis.",
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Total judul unik", f"{len(df):,}")
    c2.metric("Kategori", f"{df['category'].nunique()}")
    c3.metric("Median token/judul", f"{df['token_count'].median():.0f}")

    st.markdown("---")
    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.subheader("Distribusi panjang token judul")
        fig, ax = plt.subplots(figsize=(7, 4), facecolor=PALETTE["background"])
        ax.hist(
            df["token_count"],
            bins=30,
            color=PALETTE["teal"],
            edgecolor=PALETTE["background"],
        )
        ax.set_xlabel("Jumlah token")
        ax.set_ylabel("Jumlah judul")
        ax.set_title("Sebaran panjang judul setelah tokenisasi", loc="left")
        style_axes(ax)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    with col2:
        st.subheader("Contoh judul per kategori")
        samples = df.groupby("category")["title"].first().reset_index()
        rows_html = "".join(
            f'<div class="example-row"><span class="example-cat">'
            f"{html.escape(str(row['category']))}</span>"
            f'<span class="example-title">{html.escape(str(row["title"]))}</span></div>'
            for _, row in samples.iterrows()
        )
        st.markdown(
            f'<div class="example-list">{rows_html}</div>', unsafe_allow_html=True
        )

    st.markdown("---")
    st.subheader("Hasil eksperimen notebook")
    if os.path.exists(LCS_RESULTS_PATH):
        with open(LCS_RESULTS_PATH, encoding="utf-8") as f:
            payload = json.load(f)

        st.markdown(f"**Judul acuan:** {payload.get('query', '')}")
        top_similar = pd.DataFrame(payload.get("query_top_similar", []))
        if not top_similar.empty:
            top_similar = top_similar.rename(
                columns={"title": "Judul", "category": "Kategori"}
            )
            st.markdown("**Top-10 judul paling mirip dengan acuan**")
            st.dataframe(top_similar, hide_index=True)

        st.markdown(
            f"**Kategori pasangan terdekat:** `{payload.get('category', '')}` — "
            "pasangan judul paling mirip dalam sampel 500 judul"
        )
        pairs = pd.DataFrame(payload.get("category_top_pairs", []))
        if not pairs.empty:
            pairs = pairs.rename(columns={"judul_1": "Judul 1", "judul_2": "Judul 2"})
            st.dataframe(pairs, hide_index=True)
    else:
        st.info(
            "File `results/lcs_results.json` belum ada. Jalankan notebook `analisis_lcs_berita.ipynb`."
        )
