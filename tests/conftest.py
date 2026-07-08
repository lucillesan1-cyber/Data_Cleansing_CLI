"""Shared pytest fixtures for CSV Data Cleansing CLI tests."""

import pandas as pd
import numpy as np
import pytest
from pathlib import Path


@pytest.fixture
def sample_df() -> pd.DataFrame:
    """Return a test DataFrame with mixed dtypes, missing values, and outliers.

    Columns: id(int), name(str), age(float), score(float), city(str)
    - 25 rows total
    - name: 3 missing
    - age: 2 missing, includes outlier (99)
    - score: 0 missing, includes outlier (999)
    - city: 1 missing
    """
    np.random.seed(42)
    data = {
        "id": list(range(1, 26)),
        "name": [
            "Alice", "Bob", "Charlie", "Diana", "Eve",
            "Frank", "Grace", "Hank", "Ivy", "Jack",
            "Kate", "Leo", "Mia", "Nick", "Olivia",
            "Paul", "Quinn", "Rose", "Sam", "Tina",
            "Uma", "Victor", "Wendy", "Xander", "Yara",
        ],
        "age": [
            25, 30, 35, 28, 22,
            40, 33, 27, 31, 29,
            26, 34, 38, 24, 23,
            36, 32, 99, 28, 30,  # 99 is an outlier
            27, 29, 31, 25, 28,
        ],
        "score": [
            85.5, 92.0, 78.3, 88.1, 95.2,
            72.4, 81.0, 89.5, 76.8, 91.3,
            84.7, 79.9, 999.0, 87.2, 93.5,  # 999 is an outlier
            80.1, 74.6, 83.2, 90.4, 77.7,
            86.9, 82.3, 91.8, 75.5, 88.0,
        ],
        "city": [
            "Beijing", "Shanghai", "Beijing", None, "Shanghai",
            "Guangzhou", "Beijing", "Shanghai", "Guangzhou", "Beijing",
            "Shanghai", "Beijing", "Guangzhou", "Shanghai", "Beijing",
            "Guangzhou", "Beijing", "Shanghai", "Beijing", "Shanghai",
            "Guangzhou", "Beijing", "Shanghai", "Beijing", None,
        ],
    }
    df = pd.DataFrame(data)

    # Add some NaNs
    df.loc[2, "name"] = None
    df.loc[8, "name"] = None
    df.loc[15, "name"] = None
    df.loc[5, "age"] = None
    df.loc[12, "age"] = None
    df.loc[18, "city"] = None

    return df


@pytest.fixture
def csv_file(tmp_path: Path, sample_df: pd.DataFrame) -> Path:
    """Write sample_df to a temporary CSV file and return the path."""
    file_path = tmp_path / "test_data.csv"
    sample_df.to_csv(file_path, index=False)
    return file_path


@pytest.fixture
def empty_df() -> pd.DataFrame:
    """Return an empty DataFrame with columns."""
    return pd.DataFrame(columns=["a", "b", "c"])


@pytest.fixture
def no_missing_df() -> pd.DataFrame:
    """Return a DataFrame with no missing values."""
    return pd.DataFrame({
        "x": [1, 2, 3, 4, 5],
        "y": [10.0, 20.0, 30.0, 40.0, 50.0],
        "z": ["a", "b", "c", "d", "e"],
    })
