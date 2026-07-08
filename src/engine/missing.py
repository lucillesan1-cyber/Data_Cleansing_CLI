"""Missing value analysis and handling engine (F2, F3)."""

import pandas as pd
import numpy as np


def missing_analysis(df: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Analyze missing values per column.

    Args:
        df: The DataFrame to analyze.
        columns: Optional subset of columns. If None, analyze all columns.

    Returns:
        DataFrame with columns: column, non_null, missing, percent.
    """
    if columns is None:
        columns = list(df.columns)

    total = len(df)
    rows = []
    for col in columns:
        non_null = int(df[col].notna().sum())
        missing = total - non_null
        percent = round(missing / total * 100, 2) if total > 0 else 0.0
        rows.append({
            "column": col,
            "non_null": non_null,
            "missing": missing,
            "percent": percent,
        })
    return pd.DataFrame(rows).sort_values("missing", ascending=False).reset_index(drop=True)


def drop_na(df: pd.DataFrame, columns: list[str] | None = None) -> tuple[pd.DataFrame, int]:
    """Drop rows with missing values.

    Args:
        df: The DataFrame.
        columns: Optional subset of columns to consider. If None, all columns.

    Returns:
        (new_df, dropped_count).
    """
    before = len(df)
    if columns is None:
        new_df = df.dropna()
    else:
        new_df = df.dropna(subset=columns)
    after = len(new_df)
    return new_df, before - after


def fill_na(
    df: pd.DataFrame,
    strategy: str,
    value: str | int | float | None = None,
    columns: list[str] | None = None,
) -> tuple[pd.DataFrame, dict[str, int]]:
    """Fill missing values with the specified strategy.

    Args:
        df: The DataFrame.
        strategy: One of 'mean', 'median', 'mode', 'value'.
        value: The fill value when strategy='value'.
        columns: Columns to fill. If None, fill all columns with missing values.

    Returns:
        (new_df, {column: filled_count}).
    """
    new_df = df.copy()
    fill_counts = {}

    if columns is None:
        columns = [c for c in df.columns if df[c].isna().any()]

    for col in columns:
        before = int(new_df[col].isna().sum())
        if before == 0:
            fill_counts[col] = 0
            continue

        if strategy == "mean":
            fill_val = new_df[col].mean() if pd.api.types.is_numeric_dtype(new_df[col]) else new_df[col].mode().iloc[0] if not new_df[col].mode().empty else "N/A"
        elif strategy == "median":
            fill_val = new_df[col].median() if pd.api.types.is_numeric_dtype(new_df[col]) else new_df[col].mode().iloc[0] if not new_df[col].mode().empty else "N/A"
        elif strategy == "mode":
            fill_val = new_df[col].mode().iloc[0] if not new_df[col].mode().empty else "N/A"
        elif strategy == "value":
            fill_val = value
        else:
            raise ValueError(f"Unknown fill strategy: {strategy}")

        new_df[col] = new_df[col].fillna(fill_val)
        fill_counts[col] = before

    return new_df, fill_counts
