"""Duplicate detection and removal engine (F6)."""

import pandas as pd


def detect_duplicates(df: pd.DataFrame, subset: list[str] | None = None) -> dict:
    """Detect duplicate rows.

    Args:
        df: The DataFrame.
        subset: Columns to consider for duplicate detection. If None, all columns.

    Returns:
        Dict with keys: total_rows, duplicate_rows, unique_groups, unique_rows.
    """
    total = len(df)
    dup_mask = df.duplicated(subset=subset, keep="first")
    duplicate_count = int(dup_mask.sum())
    unique_groups = total - duplicate_count
    return {
        "total_rows": total,
        "duplicate_rows": duplicate_count,
        "unique_groups": unique_groups,
        "unique_rows": unique_groups,
    }


def drop_duplicates(
    df: pd.DataFrame,
    subset: list[str] | None = None,
    keep: str = "first",
) -> tuple[pd.DataFrame, int]:
    """Drop duplicate rows.

    Args:
        df: The DataFrame.
        subset: Columns to consider for duplicate detection.
        keep: 'first', 'last', or False (drop all duplicates).

    Returns:
        (new_df, removed_count).
    """
    before = len(df)
    keep_arg = keep if keep != "false" else False
    new_df = df.drop_duplicates(subset=subset, keep=keep_arg)
    after = len(new_df)
    return new_df, before - after
