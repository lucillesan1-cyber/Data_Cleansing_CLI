"""Tests for src/engine/select.py."""

from src.engine.select import select_columns, exclude_columns, suggest_similar


def test_select_columns(sample_df):
    result = select_columns(sample_df, ["id", "name"])
    assert list(result.columns) == ["id", "name"]
    assert len(result) == len(sample_df)


def test_select_single_column(sample_df):
    result = select_columns(sample_df, ["age"])
    assert list(result.columns) == ["age"]


def test_exclude_columns(sample_df):
    result = exclude_columns(sample_df, ["id", "name"])
    assert "id" not in result.columns
    assert "name" not in result.columns
    assert "age" in result.columns
    assert len(result) == len(sample_df)


def test_suggest_similar_exact():
    result = suggest_similar("name", ["id", "name", "age", "score"])
    assert result[0] == "name"


def test_suggest_similar_fuzzy():
    result = suggest_similar("agge", ["id", "name", "age", "score"])
    assert "age" in result


def test_suggest_similar_empty():
    result = suggest_similar("x", [])
    assert result == []
