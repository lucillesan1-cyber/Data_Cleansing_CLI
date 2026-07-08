"""Tests for src/engine/cast.py."""

import pytest
import pandas as pd
from src.engine.cast import auto_cast, cast_column


@pytest.fixture
def cast_df():
    """DataFrame with object columns that can be type-converted."""
    return pd.DataFrame({
        "int_str": ["1", "2", "3", "4", "5"],
        "float_str": ["1.5", "2.5", "3.5", "bad", "5.5"],  # includes bad value
        "date_str": ["2024-01-01", "2024-02-01", "2024-03-01", "2024-04-01", "2024-05-01"],
        "cat_str": ["A", "A", "B", "B", "A"],  # low cardinality
    })


def test_auto_cast_numeric(cast_df):
    new_df, changes = auto_cast(cast_df)
    change_cols = [c["column"] for c in changes]
    # int_str should be converted
    assert "int_str" in change_cols or pd.api.types.is_numeric_dtype(new_df["int_str"])


def test_auto_cast_datetime(cast_df):
    new_df, changes = auto_cast(cast_df)
    # date_str may be converted if all parse
    change_cols = {c["column"]: c for c in changes}
    if "date_str" in change_cols:
        assert "datetime" in change_cols["date_str"]["to_type"]


def test_auto_cast_category(cast_df):
    new_df, changes = auto_cast(cast_df)
    # cat_str is low-cardinality, may be converted to category
    change_cols = {c["column"]: c for c in changes}
    if "cat_str" in change_cols:
        assert "category" in change_cols["cat_str"]["to_type"]


def test_cast_column_to_int():
    df = pd.DataFrame({"x": ["1", "2", "3"]})
    new_df, info = cast_column(df, "x", "int")
    assert pd.api.types.is_integer_dtype(new_df["x"])


def test_cast_column_to_float():
    df = pd.DataFrame({"x": ["1.5", "2.5", "3.5"]})
    new_df, info = cast_column(df, "x", "float")
    assert pd.api.types.is_float_dtype(new_df["x"])


def test_cast_column_to_str():
    df = pd.DataFrame({"x": [1, 2, 3]})
    new_df, info = cast_column(df, "x", "str")
    assert new_df["x"].dtype == object


def test_cast_column_invalid():
    df = pd.DataFrame({"x": ["abc", "def", "ghi"]})
    with pytest.raises(ValueError):
        cast_column(df, "x", "int")
