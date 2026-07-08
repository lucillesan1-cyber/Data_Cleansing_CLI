"""Outlier detection engine (F8)."""

import pandas as pd
import numpy as np
from scipy import stats as scipy_stats


def detect_outliers_iqr(
    df: pd.DataFrame,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Detect outliers using the IQR method (1.5 * IQR).

    Adds a '<col>_is_outlier' boolean column for each analyzed column.

    Args:
        df: The DataFrame.
        columns: Numeric columns to analyze. If None, all numeric columns.

    Returns:
        DataFrame with added _is_outlier marker columns.
    """
    new_df = df.copy()
    if columns is None:
        columns = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    for col in columns:
        Q1 = new_df[col].quantile(0.25)
        Q3 = new_df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        new_df[f"{col}_is_outlier"] = (new_df[col] < lower) | (new_df[col] > upper)

    return new_df


def detect_outliers_zscore(
    df: pd.DataFrame,
    threshold: float = 3.0,
    columns: list[str] | None = None,
) -> pd.DataFrame:
    """Detect outliers using Z-score method (|z| > threshold).

    Adds a '<col>_is_outlier' boolean column for each analyzed column.

    Args:
        df: The DataFrame.
        threshold: Z-score threshold (default 3.0).
        columns: Numeric columns to analyze. If None, all numeric columns.

    Returns:
        DataFrame with added _is_outlier marker columns.
    """
    new_df = df.copy()
    if columns is None:
        columns = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    for col in columns:
        col_data = new_df[col].dropna()
        if len(col_data) == 0:
            new_df[f"{col}_is_outlier"] = False
            continue
        z_scores = np.abs(scipy_stats.zscore(col_data, nan_policy="omit"))
        # Reindex to match original
        outlier_series = pd.Series(False, index=new_df.index)
        outlier_series.loc[col_data.index] = z_scores > threshold
        new_df[f"{col}_is_outlier"] = outlier_series

    return new_df


def outlier_summary(df: pd.DataFrame, columns: list[str] | None = None) -> dict:
    """Calculate outlier counts and percentages for each column.

    Uses the IQR method.

    Args:
        df: The DataFrame.
        columns: Numeric columns to analyze.

    Returns:
        Dict mapping column name to {count, percent}.
    """
    if columns is None:
        columns = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    result = {}
    total = len(df)
    for col in columns:
        Q1 = df[col].quantile(0.25)
        Q3 = df[col].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        outlier_count = int(((df[col] < lower) | (df[col] > upper)).sum())
        result[col] = {
            "count": outlier_count,
            "percent": round(outlier_count / total * 100, 2) if total > 0 else 0.0,
        }

    return result
