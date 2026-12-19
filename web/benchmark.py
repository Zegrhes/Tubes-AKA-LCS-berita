import gc
import random
import statistics
import time

import pandas as pd

from algoritma import lcs as lc
from web.config import ALGO_ITER, ALGO_MEMO, ALGO_NAIVE, NAIVE_MAX_CALLS

CASES = ["Terburuk", "Terbaik", "Rata-rata"]

RUNNERS = {
    ALGO_ITER: lambda a, b: (lc.lcs_iterative(a, b), len(a) * len(b)),
    ALGO_NAIVE: lambda a, b: lc.lcs_recursive_naive(a, b, max_calls=NAIVE_MAX_CALLS),
    ALGO_MEMO: lc.lcs_recursive_memo,
}


def make_input(case: str, n: int, titles: list) -> tuple[tuple, tuple]:
    worst_a, worst_b = lc.make_disjoint_tokens(n)
    if case == "Terburuk":
        return worst_a, worst_b
    if case == "Terbaik":
        return worst_a, worst_a

    # judul asli paling panjang 20 kata, jadi digabung sampai cukup
    rng = random.Random(n)
    pair = []
    for _ in range(2):
        words = []
        while len(words) < n:
            words.extend(rng.choice(titles))
        pair.append(tuple(words[:n]))
    return pair[0], pair[1]


def measure(algo: str, a: tuple, b: tuple, repeats: int = 3) -> tuple[float, int, int]:
    """Median waktu dalam milidetik, panjang LCS, dan banyaknya operasi atau panggilan."""
    run = RUNNERS[algo]
    gc.disable()
    try:
        start = time.perf_counter()
        length, calls = run(a, b)
        first = time.perf_counter() - start

        samples = [first]
        if first < 0.3:
            # input kecil selesai dalam mikrodetik, jadi diulang sampai terukur
            loops = max(1, int(0.004 / max(first, 1e-7)))
            samples = []
            for _ in range(repeats):
                start = time.perf_counter()
                for _ in range(loops):
                    run(a, b)
                samples.append((time.perf_counter() - start) / loops)
    finally:
        gc.enable()
    return statistics.median(samples) * 1000, length, calls


def run_benchmark(case: str, sizes: list[int], algos: list[str], titles: list, progress=None) -> pd.DataFrame:
    rows, stopped = [], False
    steps = len(sizes) * len(algos)
    for i, n in enumerate(sizes):
        a, b = make_input(case, n, titles)
        for j, algo in enumerate(algos):
            if progress:
                progress.progress((i * len(algos) + j) / steps, f"{algo}, {n} kata")
            ms = calls = None
            if not (algo == ALGO_NAIVE and stopped):
                try:
                    ms, _, calls = measure(algo, a, b)
                except lc.CallLimitExceeded:
                    stopped = True
            rows.append({"n": n, "Algoritma": algo, "ms": ms, "panggilan": calls})
    if progress:
        progress.empty()
    return pd.DataFrame(rows)


def scan(query: tuple, df: pd.DataFrame, limit: int, algo: str) -> tuple[pd.DataFrame, float]:
    """Bandingkan satu judul dengan `limit` judul pertama."""
    subset = df.head(limit)
    run = RUNNERS[algo]
    start = time.perf_counter()
    lengths = [run(query, tokens)[0] for tokens in subset["tokens"]]
    elapsed = (time.perf_counter() - start) * 1000
    result = subset[["title", "category"]].assign(
        lcs=lengths,
        skor=[lc.similarity(n, query, t) for n, t in zip(lengths, subset["tokens"])],
    )
    return result, elapsed
