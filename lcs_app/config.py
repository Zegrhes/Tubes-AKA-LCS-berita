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

NAIVE_MAX_CALLS = 3_000_000
NAIVE_SEARCH_MAX_LIMIT = 100
NAIVE_SEARCH_MAX_CALLS = 500_000
NAIVE_BENCH_MAX_LEN = 11
NAIVE_BENCH_MAX_CALLS = 4_000_000

PALETTE = {
    "paper": "#F7F4ED",
    "ink": "#1C1F1E",
    "muted": "#6B665C",
    "grid": "#D8D1C3",
    "teal": "#145C53",
    "rust": "#B5653B",
    "slate": "#4B5D67",
    "gold": "#94742C",
}

ALGO_COLORS = {
    ALGO_ITER: PALETTE["teal"],
    ALGO_MEMO: PALETTE["rust"],
    ALGO_NAIVE: PALETTE["slate"],
}
