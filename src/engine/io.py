"""CSV file I/O engine."""

import pandas as pd
from pathlib import Path

from src.utils import detect_encoding, confirm_overwrite


def load_csv(path: str, encoding: str | None = None) -> pd.DataFrame:
    """Load a CSV file into a DataFrame, auto-detecting encoding if needed.

    Args:
        path: Path to the CSV file.
        encoding: Encoding override. If None, auto-detect.

    Returns:
        DataFrame with the CSV contents.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If the file is empty or unreadable.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(
            f"[FileNotFound] 文件不存在: {path} → 请检查文件路径是否正确"
        )

    if file_path.stat().st_size == 0:
        raise ValueError(
            f"[EmptyFile] 文件为空: {path} → 请提供包含数据的 CSV 文件"
        )

    if encoding is None:
        encoding = detect_encoding(path)

    try:
        df = pd.read_csv(file_path, encoding=encoding)
    except UnicodeDecodeError:
        # Fallback: try common encodings
        for fallback_enc in ["utf-8", "gbk", "latin-1", "cp1252"]:
            try:
                df = pd.read_csv(file_path, encoding=fallback_enc)
                break
            except UnicodeDecodeError:
                continue
        else:
            raise ValueError(
                f"[EncodingError] 无法识别文件编码 → 请使用 --encoding 手动指定编码"
            )

    if df.empty:
        raise ValueError(
            f"[EmptyData] 文件读取后无数据行: {path} → 请检查 CSV 内容"
        )

    return df


def save_csv(df: pd.DataFrame, path: str, force: bool = False) -> None:
    """Save a DataFrame to a CSV file.

    Args:
        df: DataFrame to save.
        path: Output file path.
        force: If True, overwrite existing files.

    Raises:
        FileExistsError: If the output path exists and force is False.
    """
    confirm_overwrite(path, force=force)
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
