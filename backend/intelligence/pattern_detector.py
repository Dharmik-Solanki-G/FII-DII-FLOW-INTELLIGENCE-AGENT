# backend/intelligence/pattern_detector.py

import pandas as pd
import numpy as np
from scipy.spatial.distance import cosine


def normalize_series(series: np.ndarray) -> np.ndarray:
    """Normalizes a series to [-1, 1] range."""
    rng = series.max() - series.min()
    if rng == 0:
        return np.zeros_like(series)
    return (series - series.min()) / rng * 2 - 1


def find_similar_patterns(
    df_flows: pd.DataFrame,
    lookback: int = 5,
    n_results: int = 3
) -> list:
    """
    Finds historical periods most similar to recent flow pattern.
    Uses cosine similarity on normalized FII/DII vectors.
    Returns top N matches with outcomes.
    """
    df = df_flows.copy().sort_values("date").reset_index(drop=True)

    if len(df) < lookback + 10:
        return []

    # Current pattern (last N days)
    current_fii = df["fii_net_value"].values[-lookback:]
    current_dii = df["dii_net_value"].values[-lookback:]
    current_vec = np.concatenate([
        normalize_series(current_fii),
        normalize_series(current_dii)
    ])

    matches = []

    # Slide window through history
    for i in range(lookback, len(df) - 2):
        hist_fii = df["fii_net_value"].values[i-lookback:i]
        hist_dii = df["dii_net_value"].values[i-lookback:i]
        hist_vec = np.concatenate([
            normalize_series(hist_fii),
            normalize_series(hist_dii)
        ])

        # Cosine similarity
        try:
            sim = 1 - cosine(current_vec, hist_vec)
        except:
            continue

        # Skip if too close to current (last 5 days)
        if i >= len(df) - lookback - 2:
            continue

        # Next day outcome (if available)
        next_close = df["fii_net_value"].iloc[i] if i < len(df) else None

        matches.append({
            "index": i,
            "date": str(df["date"].iloc[i])[:10],
            "similarity": round(sim, 4),
            "fii_mean": round(float(np.mean(hist_fii)), 2),
            "dii_mean": round(float(np.mean(hist_dii)), 2),
        })

    # Sort by similarity
    matches.sort(key=lambda x: x["similarity"], reverse=True)
    return matches[:n_results]
