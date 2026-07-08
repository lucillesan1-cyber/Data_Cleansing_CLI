"""Tests for src/engine/outliers.py."""

import pytest
import pandas as pd
import numpy as np
from src.engine.outliers import (
    detect_outliers_iqr,
    detect_outliers_zscore,
    outlier_summary,
)


@pytest.fixture
def outlier_df():
    """DataFrame with known outliers."""
    np.random.seed(42)
    return pd.DataFrame({
        "normal": [10] * 20,
        "with_outlier": [10] * 18 + [100, 200],  # 2 clear outliers
        "all_normal": list(range(1, 21)),
    })


def test_detect_outliers_iqr(outlier_df):
    result = detect_outliers_iqr(outlier_df, columns=["with_outlier"])
    assert "with_outlier_is_outlier" in result.columns
    assert result["with_outlier_is_outlier"].sum() == 2


def test_detect_outliers_iqr_no_outliers(outlier_df):
    result = detect_outliers_iqr(outlier_df, columns=["normal"])
    assert "normal_is_outlier" in result.columns
    assert result["normal_is_outlier"].sum() == 0


def test_detect_outliers_zscore(outlier_df):
    result = detect_outliers_zscore(outlier_df, threshold=2.0, columns=["with_outlier"])
    assert "with_outlier_is_outlier" in result.columns
    assert result["with_outlier_is_outlier"].sum() >= 1


def test_detect_outliers_zscore_no_outliers(outlier_df):
    result = detect_outliers_zscore(outlier_df, threshold=3.0, columns=["normal"])
    assert result["normal_is_outlier"].sum() == 0


def test_outlier_summary(outlier_df):
    summary = outlier_summary(outlier_df, columns=["with_outlier"])
    assert "with_outlier" in summary
    assert summary["with_outlier"]["count"] == 2
    assert summary["with_outlier"]["percent"] == 10.0


def test_outlier_summary_no_outliers(outlier_df):
    summary = outlier_summary(outlier_df, columns=["normal"])
    assert summary["normal"]["count"] == 0
    assert summary["normal"]["percent"] == 0.0


def test_outlier_summary_all_columns(outlier_df):
    summary = outlier_summary(outlier_df)
    # Should analyze all numeric columns
    assert len(summary) == 3
