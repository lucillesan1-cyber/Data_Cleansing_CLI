"""Tests for src/engine/stats.py."""

from src.engine.stats import describe


def test_describe(sample_df):
    result = describe(sample_df)
    assert not result.empty
    # Should include numeric columns: id, age, score
    assert "age" in result.columns
    assert "score" in result.columns
    assert "id" in result.columns


def test_describe_subset(sample_df):
    result = describe(sample_df, columns=["age"])
    assert "age" in result.columns
    assert "score" not in result.columns


def test_describe_no_numeric():
    import pandas as pd
    df = pd.DataFrame({"a": ["x", "y"], "b": ["p", "q"]})
    result = describe(df)
    assert result.empty


def test_describe_stats_values(sample_df):
    result = describe(sample_df, columns=["age"])
    assert "count" in result.index
    assert "mean" in result.index
    assert "std" in result.index
    assert "min" in result.index
    assert "25%" in result.index
    assert "50%" in result.index
    assert "75%" in result.index
    assert "max" in result.index
