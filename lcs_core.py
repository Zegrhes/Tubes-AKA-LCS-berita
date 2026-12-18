import random
import re
import sys

sys.setrecursionlimit(50000)

TokenSequence = tuple[str, ...]


def tokenize(text: str) -> TokenSequence:
    """Ubah judul menjadi barisan token kata huruf kecil tanpa tanda baca."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return tuple(text.split())


def lcs_iterative(a: TokenSequence, b: TokenSequence) -> int:
    """Hitung panjang LCS secara bottom-up dengan dua baris DP (O(n*m), O(min(n,m)) memori)."""
    if len(a) < len(b):
        a, b = b, a
    m = len(b)
    previous = [0] * (m + 1)
    for token_a in a:
        current = [0] * (m + 1)
        for j in range(1, m + 1):
            if token_a == b[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                above = previous[j]
                left = current[j - 1]
                if left >= above:
                    current[j] = left
                else:
                    current[j] = above
        previous = current
    return previous[m]


def lcs_table(
    a: TokenSequence, b: TokenSequence
) -> tuple[int, list[str], list[list[int]]]:
    """Hitung LCS memakai tabel DP penuh dan kembalikan (panjang, subsequence, tabel)."""
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        token_a = a[i - 1]
        current = dp[i]
        previous = dp[i - 1]
        for j in range(1, m + 1):
            if token_a == b[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                above = previous[j]
                left = current[j - 1]
                if left >= above:
                    current[j] = left
                else:
                    current[j] = above

    subsequence = []
    i, j = n, m
    while i > 0 and j > 0:
        if a[i - 1] == b[j - 1]:
            subsequence.append(a[i - 1])
            i -= 1
            j -= 1
        elif dp[i - 1][j] >= dp[i][j - 1]:
            i -= 1
        else:
            j -= 1
    subsequence.reverse()
    return dp[n][m], subsequence, dp


class CallLimitExceeded(Exception):
    """Dilempar saat rekursif naif melewati batas jumlah pemanggilan."""


def lcs_recursive_naive(
    a: TokenSequence, b: TokenSequence, max_calls: int = 2_000_000
) -> tuple[int, int]:
    """Hitung LCS rekursif tanpa memoization; kembalikan (panjang, jumlah panggilan)."""
    calls = 0

    def solve(i: int, j: int) -> int:
        nonlocal calls
        calls += 1
        if calls > max_calls:
            raise CallLimitExceeded(f"melebihi {max_calls:,} pemanggilan")
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return 1 + solve(i - 1, j - 1)
        skip_a = solve(i - 1, j)
        skip_b = solve(i, j - 1)
        if skip_a >= skip_b:
            return skip_a
        return skip_b

    return solve(len(a), len(b)), calls


def lcs_recursive_memo(a: TokenSequence, b: TokenSequence) -> tuple[int, int]:
    """Hitung LCS rekursif dengan memoization; kembalikan (panjang, jumlah panggilan)."""
    n, m = len(a), len(b)
    memo: dict[tuple[int, int], int] = {}
    calls = 0

    def solve(i: int, j: int) -> int:
        nonlocal calls
        calls += 1
        if i == 0 or j == 0:
            return 0
        key = (i, j)
        cached = memo.get(key)
        if cached is not None:
            return cached
        if a[i - 1] == b[j - 1]:
            result = 1 + solve(i - 1, j - 1)
        else:
            skip_a = solve(i - 1, j)
            skip_b = solve(i, j - 1)
            if skip_a >= skip_b:
                result = skip_a
            else:
                result = skip_b
        memo[key] = result
        return result

    return solve(n, m), calls


def similarity(lcs_length: int, a: TokenSequence, b: TokenSequence) -> float:
    """Normalisasi panjang LCS ke rentang 0..1 terhadap judul terpanjang."""
    longest = max(len(a), len(b))
    if longest == 0:
        return 0.0
    return lcs_length / longest


def make_disjoint_tokens(
    length: int, seed: int = 42
) -> tuple[TokenSequence, TokenSequence]:
    """Buat dua barisan token saling lepas untuk benchmark kasus terburuk."""
    rng = random.Random(seed)
    words_a = [f"a{i}" for i in range(max(length, 1) * 3)]
    words_b = [f"b{i}" for i in range(max(length, 1) * 3)]
    rng.shuffle(words_a)
    rng.shuffle(words_b)
    return tuple(words_a[:length]), tuple(words_b[:length])
