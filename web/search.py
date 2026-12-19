import time

import numpy as np
import pandas as pd

from algoritma import lcs as lc
from web.config import ALGO_ITER, ALGO_MEMO, NAIVE_SEARCH_MAX_CALLS


def run_search(
    query_tokens: tuple[str, ...],
    df: pd.DataFrame,
    limit: int,
    algo: str,
    progress_bar=None,
    progress_range: tuple[float, float] = (0.0, 1.0),
) -> tuple[pd.DataFrame, float, np.ndarray, list[dict]]:
    """Pindai `limit` judul pertama dengan satu algoritma LCS.

    Mengembalikan (tabel_hasil, total_waktu_komputasi_ms, array_similarity, checkpoints).
    Waktu yang dicatat hanya durasi pemanggilan LCS per judul, bukan rendering progress.
    """
    subset = df.head(limit)
    titles = subset["title"].tolist()
    categories = subset["category"].tolist()
    tokens_list = subset["tokens"].tolist()

    lengths = []
    checkpoints = []
    compute_ms = 0.0
    total = len(tokens_list)
    step = max(1, total // 100)
    progress_step = max(1, total // 8)
    start_fraction, end_fraction = progress_range

    def record_checkpoint(index: int) -> None:
        checkpoints.append(
            {
                "judul_dianalisis": index,
                "waktu_kumulatif_ms": compute_ms,
            }
        )

    def compute_length(tokens: tuple[str, ...]) -> int:
        if algo == ALGO_ITER:
            return lc.lcs_iterative(query_tokens, tokens)
        if algo == ALGO_MEMO:
            return lc.lcs_recursive_memo(query_tokens, tokens)[0]
        return lc.lcs_recursive_naive(
            query_tokens, tokens, max_calls=NAIVE_SEARCH_MAX_CALLS
        )[0]

    def measure(tokens: tuple[str, ...]) -> tuple[int, float]:
        started = time.perf_counter()
        length = compute_length(tokens)
        elapsed = (time.perf_counter() - started) * 1000
        return length, elapsed

    try:
        for index, tokens in enumerate(tokens_list, start=1):
            length, elapsed = measure(tokens)
            compute_ms += elapsed
            lengths.append(length)
            if index % step == 0 or index == total:
                record_checkpoint(index)
            if progress_bar is not None and (
                index % progress_step == 0 or index == total
            ):
                fraction = start_fraction + (end_fraction - start_fraction) * (
                    index / total
                )
                progress_bar.progress(
                    min(1.0, fraction),
                    text=f"Memindai {index:,} dari {total:,} judul dengan {algo}",
                )
    except lc.CallLimitExceeded as exc:
        raise RuntimeError(f"Naive recursion terlalu berat: {exc}") from exc

    elapsed_ms = compute_ms

    sims = [
        lc.similarity(length, query_tokens, tokens)
        for length, tokens in zip(lengths, tokens_list)
    ]
    result = pd.DataFrame(
        {
            "Judul": titles,
            "Kategori": categories,
            "LCS": lengths,
            "Similarity": [round(value, 6) for value in sims],
        }
    )
    return result, elapsed_ms, np.array(sims), checkpoints
