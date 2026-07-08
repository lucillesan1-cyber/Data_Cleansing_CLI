"""Column selection engine (F5)."""

import pandas as pd


def select_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Return a DataFrame with only the specified columns.

    Args:
        df: The DataFrame.
        columns: Column names to keep.

    Returns:
        DataFrame with selected columns.
    """
    return df[columns]


def exclude_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Return a DataFrame without the specified columns.

    Args:
        df: The DataFrame.
        columns: Column names to drop.

    Returns:
        DataFrame without the excluded columns.
    """
    return df.drop(columns=columns)


def suggest_similar(name: str, candidates: list[str], top_n: int = 3) -> list[str]:
    """Return up to top_n candidate names sorted by Levenshtein distance."""
    if not candidates:
        return []
    scored = [(_levenshtein(name, c), c) for c in candidates]
    scored.sort(key=lambda x: x[0])
    return [c for _, c in scored[:top_n]]


def _levenshtein(a: str, b: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(a) < len(b):
        return _levenshtein(b, a)
    if len(b) == 0:
        return len(a)
    prev = range(len(b) + 1)
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            insert = prev[j + 1] + 1
            delete = curr[j] + 1
            sub = prev[j] + (0 if ca == cb else 1)
            curr.append(min(insert, delete, sub))
        prev = curr
    return prev[-1]
