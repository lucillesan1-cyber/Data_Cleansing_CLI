"""Data type conversion engine (F7)."""

import pandas as pd


def auto_cast(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Auto-detect and convert column types.

    Tries to convert: object columns to numeric/datetime, low-cardinality
    strings to category.

    Args:
        df: The DataFrame.

    Returns:
        (new_df, changes) where changes is a list of {column, from_type, to_type, failed}.
    """
    new_df = df.copy()
    changes = []

    for col in new_df.columns:
        series = new_df[col]
        original_dtype = str(series.dtype)

        # Skip non-string/object columns for auto-cast (they're already typed)
        if not (pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)):
            continue

        converted = False
        failed = 0

        # Try numeric first (most common use case)
        try:
            converted_series = pd.to_numeric(series, errors="coerce")
            non_null = series.notna().sum()
            converted_non_null = converted_series.notna().sum()
            if non_null > 0 and converted_non_null / non_null >= 0.7:
                new_df[col] = converted_series
                failed = int(non_null - converted_non_null)
                changes.append({
                    "column": col,
                    "from_type": original_dtype,
                    "to_type": "float64",
                    "failed": failed,
                })
                continue
        except (ValueError, TypeError):
            pass

        # Try datetime
        try:
            converted_series = pd.to_datetime(series, errors="coerce")
            non_null = series.notna().sum()
            converted_non_null = converted_series.notna().sum()
            if non_null > 0 and converted_non_null / non_null >= 0.7:
                new_df[col] = converted_series
                failed = int(non_null - converted_non_null)
                changes.append({
                    "column": col,
                    "from_type": original_dtype,
                    "to_type": "datetime64[ns]",
                    "failed": failed,
                })
                continue
        except (ValueError, TypeError):
            pass

        # Try category for low-cardinality columns
        unique_ratio = series.nunique() / series.notna().sum() if series.notna().sum() > 0 else 1
        if unique_ratio < 0.2:
            new_df[col] = series.astype("category")
            changes.append({
                "column": col,
                "from_type": original_dtype,
                "to_type": "category",
                "failed": 0,
            })

    return new_df, changes


def cast_column(
    df: pd.DataFrame,
    col: str,
    dtype: str,
) -> tuple[pd.DataFrame, dict]:
    """Convert a single column to the specified type.

    Args:
        df: The DataFrame.
        col: Column name.
        dtype: Target dtype: 'int', 'float', 'str', 'datetime', 'category', 'bool'.

    Returns:
        (new_df, {column, from_type, to_type, failed}).
    """
    new_df = df.copy()
    original_dtype = str(new_df[col].dtype)
    failed = 0

    type_map = {
        "int": "int64",
        "float": "float64",
        "str": "object",
        "datetime": "datetime64[ns]",
        "category": "category",
        "bool": "bool",
    }

    target = type_map.get(dtype, dtype)

    try:
        if dtype == "datetime":
            before = new_df[col].notna().sum()
            new_df[col] = pd.to_datetime(new_df[col], errors="coerce")
            after = new_df[col].notna().sum()
            failed = int(before - after)
        elif dtype == "bool":
            new_df[col] = new_df[col].astype(bool, errors="ignore")
        else:
            new_df[col] = new_df[col].astype(target)
    except (ValueError, TypeError) as e:
        raise ValueError(f"无法将列 '{col}' 转换为 {dtype}: {e}")

    return new_df, {
        "column": col,
        "from_type": original_dtype,
        "to_type": target,
        "failed": failed,
    }
