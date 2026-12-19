import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "notebook", "indonesian-news-title.csv")
ASSETS_DIR = os.path.join(BASE_DIR, "web", "assets")

ALGO_ITER = "Iteratif"
ALGO_NAIVE = "Rekursif"
ALGO_MEMO = "Rekursif dengan memoisasi"
ALGOS = [ALGO_ITER, ALGO_NAIVE, ALGO_MEMO]
ALGO_COLORS = {ALGO_ITER: "#6D28D9", ALGO_NAIVE: "#E8710A", ALGO_MEMO: "#1B1C19"}

# cukup untuk kasus terburuk 12 kata per judul
NAIVE_MAX_CALLS = 6_000_000
