import os

import streamlit as st

from web import ui
from web.config import ASSETS_DIR, DATA_PATH
from web.data import load_data
from web.halaman import benchmark_page, compare_page, search_page, theory_page


def main() -> None:
    st.set_page_config(page_title="LCS Judul Berita", layout="wide")
    ui.inject_css()
    if not os.path.exists(DATA_PATH):
        st.error(f"Dataset tidak ditemukan di `{DATA_PATH}`.")
        st.stop()
    df = load_data(DATA_PATH)

    st.logo(os.path.join(ASSETS_DIR, "logo.svg"), size="large")
    pages = [
        st.Page(lambda: benchmark_page.render(df), title="Running Time", url_path="running-time", default=True),
        st.Page(lambda: compare_page.render(df), title="Bandingkan Judul", url_path="bandingkan"),
        st.Page(lambda: search_page.render(df), title="Cari Judul Mirip", url_path="cari"),
        st.Page(theory_page.render, title="Teori", url_path="teori"),
    ]
    st.navigation(pages, position="top").run()
    st.html(
        '<div class="kaki">'
        "<p>Tim Kebangkitan, IF-49-11: Alfandi Hassan (103012530053), Muhammad Rakan Arami "
        "(1012500393), Syahran Fadhil Dafanindra (1012500120)</p>"
        f"<p>Dataset: Indonesian News Title, ibamibrahim (Kaggle), {ui.count(len(df))} judul</p>"
        "</div>"
    )


if __name__ == "__main__":
    main()
