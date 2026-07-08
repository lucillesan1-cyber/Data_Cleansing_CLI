"""Descriptive statistics engine (F4)."""

import pandas as pd
import numpy as np


def describe(df: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Compute descriptive statistics for numeric columns.

    Args:
        df: The DataFrame.
        columns: Optional subset of numeric columns. If None, all numeric columns.

    Returns:
        DataFrame with describe() output: count, mean, std, min, 25%, 50%, 75%, max.
    """
    if columns is not None:
        numeric_cols = [c for c in columns if pd.api.types.is_numeric_dtype(df[c])]
    else:
        numeric_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]

    if not numeric_cols:
        return pd.DataFrame()

    return df[numeric_cols].describe()
