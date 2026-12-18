import os

import pandas as pd
import streamlit as st

import lcs_core as lc


@st.cache_data(show_spinner="Memuat dataset judul berita...")
def load_data(path: str) -> pd.DataFrame:
    """Muat dataset, bersihkan judul duplikat/kosong, lalu tambahkan kolom tokens."""
    df = pd.read_csv(path, usecols=["title", "category"])
    df = df.dropna(subset=["title"]).copy()
    df["title"] = df["title"].astype(str).str.strip()
    df = df[df["title"] != ""]
    df = df.drop_duplicates(subset=["title"]).reset_index(drop=True)
    df["tokens"] = df["title"].map(lc.tokenize)
    df["token_count"] = df["tokens"].map(len)
    return df


def save_csv(df: pd.DataFrame, path: str) -> None:
    """Simpan DataFrame ke CSV dan buat foldernya bila belum ada."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)


def parse_sizes(text: str) -> list[int]:
    """Ubah teks '1, 10, 100' menjadi daftar bilangan bulat positif unik terurut."""
    sizes = []
    for part in text.split(","):
        part = part.strip()
        if part.isdigit() and int(part) > 0:
            sizes.append(int(part))
    return sorted(set(sizes))
