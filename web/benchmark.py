import time

import pandas as pd

from algoritma import lcs as lc
from web.config import NAIVE_BENCH_MAX_CALLS, NAIVE_BENCH_MAX_LEN


def run_length_benchmark(sizes: list[int]) -> pd.DataFrame:
    """Bandingkan iteratif, rekursif dengan memoisasi, dan naive recursion pada panjang string sintetis."""
    rows = []
    for length in sizes:
        tokens_a, tokens_b = lc.make_disjoint_tokens(length)

        start = time.perf_counter()
        lc.lcs_iterative(tokens_a, tokens_b)
        iterative_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        lc.lcs_recursive_memo(tokens_a, tokens_b)
        memo_ms = (time.perf_counter() - start) * 1000

        naive_ms = None
        naive_calls = None
        naive_status = f"dilewati (panjang > {NAIVE_BENCH_MAX_LEN})"
        if length <= NAIVE_BENCH_MAX_LEN:
            start = time.perf_counter()
            try:
                _, calls = lc.lcs_recursive_naive(
                    tokens_a, tokens_b, max_calls=NAIVE_BENCH_MAX_CALLS
                )
                naive_ms = round((time.perf_counter() - start) * 1000, 4)
                naive_calls = int(calls)
                naive_status = "selesai"
            except lc.CallLimitExceeded:
                naive_status = f"timeout (>{NAIVE_BENCH_MAX_CALLS:,} panggilan)"

        rows.append(
            {
                "Ukuran (token)": length,
                "Iteratif (ms)": round(iterative_ms, 4),
                "Rekursif dengan memoisasi (ms)": round(memo_ms, 4),
                "Naive Recursion (ms)": naive_ms,
                "Panggilan Naive Recursion": naive_calls,
                "Status Naive Recursion": naive_status,
                "Rasio Memoisasi/Iteratif": round(memo_ms / iterative_ms, 2)
                if iterative_ms > 0
                else None,
            }
        )
    return pd.DataFrame(rows)


def run_scan_benchmark(
    query_tokens: tuple[str, ...], df: pd.DataFrame, sizes: list[int]
) -> pd.DataFrame:
    """Bandingkan iteratif vs rekursif dengan memoisasi saat memindai N judul pertama dataset."""
    rows = []
    all_tokens = df["tokens"].tolist()
    for size in sizes:
        effective_size = min(size, len(all_tokens))
        subset = all_tokens[:effective_size]

        start = time.perf_counter()
        for tokens in subset:
            lc.lcs_iterative(query_tokens, tokens)
        iterative_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        for tokens in subset:
            lc.lcs_recursive_memo(query_tokens, tokens)
        memo_ms = (time.perf_counter() - start) * 1000

        rows.append(
            {
                "Jumlah Judul (N)": size,
                "Iteratif (ms)": round(iterative_ms, 4),
                "Rekursif dengan memoisasi (ms)": round(memo_ms, 4),
                "Rasio Memoisasi/Iteratif": round(memo_ms / iterative_ms, 2)
                if iterative_ms > 0
                else None,
            }
        )
    return pd.DataFrame(rows)
