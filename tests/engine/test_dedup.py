"""Tests for src/engine/dedup.py."""

import pytest
import pandas as pd
from src.engine.dedup import detect_duplicates, drop_duplicates


@pytest.fixture
def dup_df():
    """DataFrame with some duplicate rows."""
    return pd.DataFrame({
        "id": [1, 2, 2, 3, 4, 4, 4],
        "name": ["a", "b", "b", "c", "d", "d", "d"],
        "val": [10, 20, 20, 30, 40, 40, 40],
    })


def test_detect_duplicates(dup_df):
    info = detect_duplicates(dup_df)
    assert info["total_rows"] == 7
    assert info["duplicate_rows"] == 3  # id=2 (1 dup), id=4 (2 dups)
    assert info["unique_rows"] == 4


def test_detect_duplicates_subset(dup_df):
    info = detect_duplicates(dup_df, subset=["id"])
    assert info["duplicate_rows"] == 3


def test_detect_duplicates_no_duplicates(sample_df):
    info = detect_duplicates(sample_df)
    assert info["duplicate_rows"] == 0


def test_drop_duplicates_keep_first(dup_df):
    new_df, removed = drop_duplicates(dup_df, keep="first")
    assert removed == 3
    assert len(new_df) == 4


def test_drop_duplicates_keep_last(dup_df):
    new_df, removed = drop_duplicates(dup_df, keep="last")
    assert removed == 3
    assert len(new_df) == 4


def test_drop_duplicates_keep_false(dup_df):
    new_df, removed = drop_duplicates(dup_df, keep="false")
    assert removed == 5  # All rows from ids 2 and 4 are removed (2 + 3 = 5)
    assert 2 not in new_df["id"].values
    assert 4 not in new_df["id"].values
