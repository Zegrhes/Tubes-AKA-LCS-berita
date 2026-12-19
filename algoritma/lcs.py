"""LCS (Longest Common Subsequence) untuk dua judul, dihitung per kata."""
import re
import sys

sys.setrecursionlimit(50000)  # rekursi bisa sedalam jumlah kata kedua judul


def tokenize(text):
    """Judul menjadi daftar kata huruf kecil tanpa tanda baca."""
    return tuple(re.sub(r"[^a-z0-9\s]", " ", text.lower()).split())


def lcs_iterative(a, b):
    """Isi tabel baris demi baris. Cukup simpan baris sebelumnya."""
    if len(a) < len(b):
        a, b = b, a
    previous = [0] * (len(b) + 1)
    for word in a:
        current = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if word == b[j - 1]:
                current[j] = previous[j - 1] + 1
            else:
                up, left = previous[j], current[j - 1]
                current[j] = up if up > left else left
        previous = current
    return previous[-1]


def lcs_table(a, b):
    """Sama seperti iteratif, tetapi tabelnya disimpan untuk mencari kata yang cocok."""
    table = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                table[i][j] = table[i - 1][j - 1] + 1
            else:
                table[i][j] = max(table[i - 1][j], table[i][j - 1])

    words, i, j = [], len(a), len(b)
    while i and j:
        if a[i - 1] == b[j - 1]:
            words.append(a[i - 1])
            i, j = i - 1, j - 1
        elif table[i - 1][j] >= table[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return table[-1][-1], words[::-1], table


class CallLimitExceeded(Exception):
    """Rekursif naif dihentikan karena terlalu banyak memanggil dirinya."""


def lcs_recursive_naive(a, b, max_calls=2_000_000):
    """Rekursif biasa. Mengembalikan (panjang LCS, jumlah panggilan)."""
    calls = 0

    def solve(i, j):
        nonlocal calls
        calls += 1
        if calls > max_calls:
            raise CallLimitExceeded(f"melebihi {max_calls:,} pemanggilan")
        if i == 0 or j == 0:
            return 0
        if a[i - 1] == b[j - 1]:
            return 1 + solve(i - 1, j - 1)
        up, left = solve(i - 1, j), solve(i, j - 1)
        return up if up > left else left

    return solve(len(a), len(b)), calls


def lcs_recursive_memo(a, b):
    """Rekursif yang mengingat jawaban. Mengembalikan (panjang LCS, jumlah panggilan)."""
    memo = {}
    calls = 0

    def solve(i, j):
        nonlocal calls
        calls += 1
        if i == 0 or j == 0:
            return 0
        if (i, j) not in memo:
            if a[i - 1] == b[j - 1]:
                memo[i, j] = 1 + solve(i - 1, j - 1)
            else:
                up, left = solve(i - 1, j), solve(i, j - 1)
                memo[i, j] = up if up > left else left
        return memo[i, j]

    return solve(len(a), len(b)), calls


def similarity(lcs_length, a, b):
    """Skor 0 sampai 1, dibagi panjang judul yang lebih panjang."""
    longest = max(len(a), len(b))
    return lcs_length / longest if longest else 0.0


def make_disjoint_tokens(length):
    """Dua daftar tanpa kata yang sama, yaitu kasus terburuk."""
    return tuple(f"a{i}" for i in range(length)), tuple(f"b{i}" for i in range(length))
