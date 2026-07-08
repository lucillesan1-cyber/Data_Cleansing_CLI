"""CSV profile / basic info engine (F1)."""

import os
import pandas as pd


def profile(df: pd.DataFrame, file_path: str) -> dict:
    """Return a dict with basic file info: rows, columns, dtypes, memory, file_size.

    Args:
        df: The loaded DataFrame.
        file_path: Path to the original CSV file.

    Returns:
        A dict with keys: file, rows, columns, dtypes, memory_usage, file_size.
    """
    dtypes = {col: str(dtype) for col, dtype in df.dtypes.items()}
    memory_usage = df.memory_usage(deep=True).sum()

    file_size = 0
    if os.path.exists(file_path):
        file_size = os.path.getsize(file_path)

    return {
        "file": os.path.basename(file_path),
        "rows": len(df),
        "columns": len(df.columns),
        "dtypes": dtypes,
        "memory_usage": memory_usage,
        "file_size": file_size,
    }
