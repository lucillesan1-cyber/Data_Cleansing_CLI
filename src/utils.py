"""Utility functions for CSV Data Cleansing CLI."""

import os
from pathlib import Path


def detect_encoding(path: str) -> str:
    """Auto-detect file encoding. Returns 'utf-8', 'gbk', etc."""
    import chardet

    with open(path, "rb") as f:
        raw = f.read(100_000)
    result = chardet.detect(raw)
    encoding = result.get("encoding", "utf-8")
    if encoding is None or encoding.lower() == "ascii":
        encoding = "utf-8"
    # Normalize common aliases
    encoding_map = {
        "gb2312": "gbk",
        "gb18030": "gbk",
    }
    return encoding_map.get(encoding.lower(), encoding)


def format_error(error_type: str, detail: str, suggestion: str) -> str:
    """Format an error message as [type] detail -> suggestion."""
    return f"[{error_type}] {detail} → {suggestion}"


def validate_columns(df, columns: list[str]) -> tuple[list[str], dict[str, list[str]]]:
    """Check if column names exist in the DataFrame.

    Returns (invalid_columns, suggestions_dict) where suggestions_dict maps
    each invalid column name to a list of up to 3 similar column names.
    """
    existing = set(df.columns)
    invalid = [c for c in columns if c not in existing]
    suggestions = {}
    for col in invalid:
        suggestions[col] = suggest_similar(col, list(existing))
    return invalid, suggestions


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


def confirm_overwrite(path: str, force: bool = False) -> None:
    """Raise FileExistsError if path exists and force is False."""
    if Path(path).exists() and not force:
        raise FileExistsError(
            format_error(
                "FileExists",
                f"输出文件已存在: {path}",
                "使用 --force 强制覆盖，或指定其他输出路径",
            )
        )


def human_size(size_bytes: int) -> str:
    """Convert bytes to a human-readable string like '2.3 MB'."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024**2:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024**3:
        return f"{size_bytes / 1024**2:.1f} MB"
    else:
        return f"{size_bytes / 1024**3:.1f} GB"
