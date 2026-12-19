import pandas as pd
import streamlit as st

MAX_TITLE_OPTIONS = 200


def _filtered_titles(df: pd.DataFrame, category: str, keyword: str) -> pd.DataFrame:
    filtered = df
    if category != "Semua kategori":
        filtered = filtered[filtered["category"] == category]
    keyword = keyword.strip()
    if keyword:
        filtered = filtered[
            filtered["title"].str.contains(keyword, case=False, regex=False)
        ]
    return filtered


def _result_caption(total: int) -> str:
    if total == 0:
        return "0 judul cocok. Coba kata kunci lain."
    if total > MAX_TITLE_OPTIONS:
        return f"{total:,} judul cocok, menampilkan {MAX_TITLE_OPTIONS} pertama"
    return f"{total:,} judul cocok"


def title_picker(label: str, key_prefix: str, df: pd.DataFrame) -> str:
    """Komponen pemilih judul dari dataset: filter kategori + kata kunci + dropdown."""
    st.markdown(f'<div class="field-label">{label}</div>', unsafe_allow_html=True)
    categories = sorted(df["category"].dropna().unique().tolist())
    category = st.selectbox(
        "Kategori", ["Semua kategori"] + categories, key=f"{key_prefix}_cat"
    )
    keyword = st.text_input(
        "Cari kata kunci",
        key=f"{key_prefix}_kw",
        placeholder="misal: emas, corona, timnas",
    )
    filtered = _filtered_titles(df, category, keyword)
    total = len(filtered)
    st.caption(_result_caption(total))
    if total == 0:
        st.selectbox(
            "Pilih judul",
            ["Tidak ada judul yang cocok"],
            key=f"{key_prefix}_pick",
            disabled=True,
        )
        return ""
    options = filtered["title"].head(MAX_TITLE_OPTIONS).tolist()
    return st.selectbox("Pilih judul", options, key=f"{key_prefix}_pick")


def render_empirical_section(analysis: pd.DataFrame, note: str) -> None:
    """Tabel perbandingan hasil regresi empiris terhadap prediksi teori."""
    st.subheader("Uji empiris terhadap teori")
    st.caption(
        "Eksponen dan laju pertumbuhan dihitung dengan regresi kuadrat terkecil pada data "
        "log-log. Prediksi teori menjadi pembanding; R² menunjukkan kecocokan garis regresi."
    )
    st.dataframe(analysis, hide_index=True)
    st.caption(note)
