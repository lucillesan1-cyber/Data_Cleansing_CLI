"""Tests for src/engine/missing.py."""

import pytest
import pandas as pd
from src.engine.missing import missing_analysis, drop_na, fill_na


def test_missing_analysis(sample_df):
    result = missing_analysis(sample_df)
    assert not result.empty
    assert "column" in result.columns
    assert "missing" in result.columns
    assert "percent" in result.columns
    # name has 3 missing
    name_row = result[result["column"] == "name"].iloc[0]
    assert name_row["missing"] == 3


def test_missing_analysis_subset(sample_df):
    result = missing_analysis(sample_df, columns=["name", "age"])
    assert len(result) == 2


def test_missing_analysis_no_missing(no_missing_df):
    result = missing_analysis(no_missing_df)
    assert all(result["missing"] == 0)


def test_drop_na(sample_df):
    before = len(sample_df)
    new_df, dropped = drop_na(sample_df)
    assert dropped > 0
    assert len(new_df) == before - dropped
    assert new_df.isna().sum().sum() == 0


def test_drop_na_subset(sample_df):
    # Only consider name column for dropping
    new_df, dropped = drop_na(sample_df, columns=["name"])
    assert dropped == 3  # name has 3 missing
    assert new_df["name"].isna().sum() == 0


def test_fill_na_mean(sample_df):
    new_df, counts = fill_na(sample_df, strategy="mean", columns=["age"])
    assert counts["age"] == 2  # age had 2 missing
    assert new_df["age"].isna().sum() == 0


def test_fill_na_median(sample_df):
    new_df, counts = fill_na(sample_df, strategy="median", columns=["age"])
    assert counts["age"] == 2
    assert new_df["age"].isna().sum() == 0


def test_fill_na_value(sample_df):
    new_df, counts = fill_na(sample_df, strategy="value", value=-1, columns=["age"])
    assert counts["age"] == 2
    assert (new_df["age"] == -1).sum() >= 2


def test_fill_na_mode(sample_df):
    new_df, counts = fill_na(sample_df, strategy="mode", columns=["city"])
    assert counts["city"] >= 1
    assert new_df["city"].isna().sum() == 0


def test_fill_na_unknown_strategy(sample_df):
    with pytest.raises(ValueError):
        fill_na(sample_df, strategy="invalid", columns=["age"])
