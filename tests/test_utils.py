"""Tests for src/utils.py."""

import pytest
import pandas as pd
from pathlib import Path
from src.utils import (
    format_error,
    validate_columns,
    suggest_similar,
    confirm_overwrite,
    human_size,
)


def test_format_error():
    result = format_error("TestError", "something broke", "try fixing it")
    assert "[TestError]" in result
    assert "something broke" in result
    assert "→" in result
    assert "try fixing it" in result


def test_validate_columns_all_exist(sample_df):
    invalid, suggestions = validate_columns(sample_df, ["id", "name"])
    assert invalid == []
    assert suggestions == {}


def test_validate_columns_some_missing(sample_df):
    invalid, suggestions = validate_columns(sample_df, ["id", "not_a_column", "also_fake"])
    assert len(invalid) == 2
    assert "not_a_column" in invalid
    assert "also_fake" in invalid
    assert "not_a_column" in suggestions
    assert "also_fake" in suggestions


def test_validate_columns_all_missing(sample_df):
    invalid, suggestions = validate_columns(sample_df, ["x", "y", "z"])
    assert len(invalid) == 3


def test_suggest_similar_exact_match():
    result = suggest_similar("name", ["id", "name", "age", "score"])
    assert result[0] == "name"


def test_suggest_similar_close_match():
    result = suggest_similar("nam", ["id", "name", "age", "score"])
    assert "name" in result


def test_suggest_similar_empty_candidates():
    result = suggest_similar("x", [])
    assert result == []


def test_confirm_overwrite_file_exists_no_force(tmp_path):
    f = tmp_path / "existing.csv"
    f.write_text("data")
    with pytest.raises(FileExistsError):
        confirm_overwrite(str(f), force=False)


def test_confirm_overwrite_file_exists_with_force(tmp_path):
    f = tmp_path / "existing.csv"
    f.write_text("data")
    # Should not raise
    confirm_overwrite(str(f), force=True)


def test_confirm_overwrite_file_not_exists(tmp_path):
    f = tmp_path / "nonexistent.csv"
    # Should not raise
    confirm_overwrite(str(f), force=False)


def test_human_size_bytes():
    assert human_size(500) == "500 B"
    assert human_size(1024) == "1.0 KB"
    assert human_size(1536) == "1.5 KB"
    assert human_size(1048576) == "1.0 MB"
    assert human_size(1073741824) == "1.0 GB"
