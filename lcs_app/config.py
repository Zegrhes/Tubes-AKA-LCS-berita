import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "indonesian-news-title.csv")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
BENCH_LEN_PATH = os.path.join(RESULTS_DIR, "benchmark_panjang.csv")
BENCH_SCAN_PATH = os.path.join(RESULTS_DIR, "benchmark_scan.csv")
LCS_RESULTS_PATH = os.path.join(RESULTS_DIR, "lcs_results.json")

ALGO_ITER = "Iteratif (Bottom-Up DP)"
ALGO_MEMO = "Rekursif + Memoization"
ALGO_NAIVE = "Rekursif Naif"
ALGOS = [ALGO_ITER, ALGO_MEMO, ALGO_NAIVE]
ALGO_SHORT = {
    ALGO_ITER: "Iteratif",
    ALGO_MEMO: "Rekursif + Memo",
    ALGO_NAIVE: "Rekursif Naif",
}

NAIVE_MAX_CALLS = 3_000_000
NAIVE_SEARCH_MAX_LIMIT = 100
NAIVE_SEARCH_MAX_CALLS = 500_000
NAIVE_BENCH_MAX_LEN = 11
NAIVE_BENCH_MAX_CALLS = 4_000_000

PALETTE = {
    "background": "#0F1412",
    "surface": "#171D1B",
    "text": "#E9E5DA",
    "muted": "#9B9589",
    "grid": "#2B3531",
    "teal": "#5DB7A6",
    "amber": "#E0A458",
    "coral": "#D97A6C",
    "blue": "#7FA8C9",
}

ALGO_COLORS = {
    ALGO_ITER: PALETTE["teal"],
    ALGO_MEMO: PALETTE["amber"],
    ALGO_NAIVE: PALETTE["coral"],
}
