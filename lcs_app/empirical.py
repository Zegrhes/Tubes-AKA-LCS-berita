import math

import numpy as np
import pandas as pd

from lcs_app.config import ALGO_ITER, ALGO_MEMO, ALGO_SHORT

POWER_PREDICTION = 2.0
LINEAR_PREDICTION = 1.0
EXPONENTIAL_BASE_PREDICTION = 4.0
EXPONENTIAL_RATE_PREDICTION = math.log(EXPONENTIAL_BASE_PREDICTION)
TOLERANCE = 0.35


def _linear_regression(x: np.ndarray, y: np.ndarray) -> dict:
    slope, intercept = np.polyfit(x, y, 1)
    predicted = slope * x + intercept
    residuals = y - predicted
    ss_res = float(np.sum(residuals**2))
    ss_tot = float(np.sum((y - np.mean(y)) ** 2))
    r_squared = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
    return {"slope": float(slope), "r2": r_squared, "points": len(x)}


def fit_power_law(x, y) -> dict | None:
    """Regresi log-log: y = a * x^k, mengembalikan eksponen k dan R²."""
    x_values = np.asarray(x, dtype=float)
    y_values = np.asarray(y, dtype=float)
    mask = (
        np.isfinite(x_values) & np.isfinite(y_values) & (x_values > 0) & (y_values > 0)
    )
    x_values = x_values[mask]
    y_values = y_values[mask]
    if len(x_values) < 2:
        return None
    return _linear_regression(np.log(x_values), np.log(y_values))


def fit_exponential(x, y) -> dict | None:
    """Regresi semilog: y = a * b^x, mengembalikan laju ln(b) dan R²."""
    x_values = np.asarray(x, dtype=float)
    y_values = np.asarray(y, dtype=float)
    mask = np.isfinite(x_values) & np.isfinite(y_values) & (y_values > 0)
    x_values = x_values[mask]
    y_values = y_values[mask]
    if len(x_values) < 2:
        return None
    return _linear_regression(x_values, np.log(y_values))


def agreement_label(observed: float, expected: float) -> str:
    deviation = abs(observed - expected)
    if deviation <= TOLERANCE:
        return "sesuai"
    if deviation <= TOLERANCE * 2:
        return "mendekati"
    return "menyimpang"


def _power_row(
    label: str,
    theory: str,
    prediction: float,
    x,
    y,
) -> dict:
    fit = fit_power_law(x, y)
    if fit is None:
        return {
            "Algoritma": label,
            "Teori": theory,
            "Prediksi": f"eksponen {prediction:.2f}",
            "Empiris": "data kurang",
            "R²": None,
            "Titik": 0,
            "Kesesuaian": "tidak cukup data",
        }
    observed = fit["slope"]
    return {
        "Algoritma": label,
        "Teori": theory,
        "Prediksi": f"eksponen {prediction:.2f}",
        "Empiris": f"eksponen {observed:.2f}",
        "R²": round(fit["r2"], 3),
        "Titik": fit["points"],
        "Kesesuaian": agreement_label(observed, prediction),
    }


def _exponential_row(label: str, theory: str, x, y) -> dict:
    fit = fit_exponential(x, y)
    if fit is None:
        return {
            "Algoritma": label,
            "Teori": theory,
            "Prediksi": f"{EXPONENTIAL_BASE_PREDICTION:.2f}× per token",
            "Empiris": "data kurang",
            "R²": None,
            "Titik": 0,
            "Kesesuaian": "tidak cukup data",
        }
    observed_rate = fit["slope"]
    observed_base = math.exp(observed_rate)
    return {
        "Algoritma": label,
        "Teori": theory,
        "Prediksi": f"{EXPONENTIAL_BASE_PREDICTION:.2f}× per token",
        "Empiris": f"{observed_base:.2f}× per token",
        "R²": round(fit["r2"], 3),
        "Titik": fit["points"],
        "Kesesuaian": agreement_label(observed_rate, EXPONENTIAL_RATE_PREDICTION),
    }


def analyze_length_scaling(bench_df: pd.DataFrame) -> pd.DataFrame:
    """Uji empiris benchmark panjang judul: polinomial Θ(L²) dan eksponensial O(4^L)."""
    rows = []
    length = bench_df["Ukuran (token)"].to_numpy(dtype=float)
    for label, column in [
        (ALGO_SHORT[ALGO_ITER], "Iteratif (ms)"),
        (ALGO_SHORT[ALGO_MEMO], "Rekursif Memo (ms)"),
    ]:
        rows.append(
            _power_row(
                label,
                "Θ(n·m), n = m = L → L²",
                POWER_PREDICTION,
                length,
                bench_df[column].to_numpy(dtype=float),
            )
        )

    rows.append(
        _exponential_row(
            "Rekursif Naif (waktu)",
            "O(2^(n+m)) → O(4^L)",
            length,
            pd.to_numeric(bench_df["Rekursif Naif (ms)"], errors="coerce").to_numpy(
                dtype=float
            ),
        )
    )
    rows.append(
        _exponential_row(
            "Rekursif Naif (panggilan)",
            "O(2^(n+m)) → O(4^L)",
            length,
            pd.to_numeric(bench_df["Panggilan Naif"], errors="coerce").to_numpy(
                dtype=float
            ),
        )
    )
    return pd.DataFrame(rows)


def analyze_scan_scaling(scan_df: pd.DataFrame) -> pd.DataFrame:
    """Uji empiris benchmark pemindaian: total waktu linear terhadap jumlah judul N."""
    x = scan_df["Jumlah Judul (N)"].to_numpy(dtype=float)
    rows = []
    for label, column in [
        (ALGO_SHORT[ALGO_ITER], "Iteratif (ms)"),
        (ALGO_SHORT[ALGO_MEMO], "Rekursif Memo (ms)"),
    ]:
        rows.append(
            _power_row(
                label,
                "Θ(N · n · m) → linear terhadap N",
                LINEAR_PREDICTION,
                x,
                scan_df[column].to_numpy(dtype=float),
            )
        )
    return pd.DataFrame(rows)


def analyze_time_lapse_scaling(timing_rows: list[dict]) -> pd.DataFrame:
    """Uji empiris time lapse pencarian: waktu kumulatif linear terhadap jumlah judul dianalisis."""
    rows = []
    for row in timing_rows:
        checkpoints = row["_checkpoints"]
        x = [item["judul_dianalisis"] for item in checkpoints]
        y = [item["waktu_kumulatif_ms"] for item in checkpoints]
        label = ALGO_SHORT.get(row["Algoritma"], row["Algoritma"])
        rows.append(
            _power_row(
                label,
                "Θ(N · n · m) → linear terhadap N",
                LINEAR_PREDICTION,
                x,
                y,
            )
        )
    return pd.DataFrame(rows)
