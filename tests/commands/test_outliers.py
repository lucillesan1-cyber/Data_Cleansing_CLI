"""Integration tests for commands/outliers.py."""

import argparse
import pytest
import pandas as pd
from src.commands.outliers import run


@pytest.fixture
def outlier_csv(tmp_path):
    """Create a CSV with known outliers."""
    import numpy as np
    np.random.seed(42)
    df = pd.DataFrame({
        "normal": [10] * 20,
        "with_outlier": [10] * 18 + [100, 200],
    })
    p = tmp_path / "outlier.csv"
    df.to_csv(p, index=False)
    return p


def make_args(**kwargs):
    defaults = {
        "file": "", "encoding": None, "method": "iqr",
        "threshold": 3.0, "columns": None, "export": None,
        "force": False, "func": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_outliers_iqr(outlier_csv):
    args = make_args(file=str(outlier_csv), method="iqr")
    exit_code = run(args)
    assert exit_code == 0


def test_outliers_zscore(outlier_csv):
    args = make_args(file=str(outlier_csv), method="zscore", threshold=2.0)
    exit_code = run(args)
    assert exit_code == 0


def test_outliers_with_export(outlier_csv, tmp_path):
    out = tmp_path / "marked.csv"
    args = make_args(file=str(outlier_csv), method="iqr", export=str(out))
    exit_code = run(args)
    assert exit_code == 0
    assert out.exists()
    df = pd.read_csv(out)
    assert "with_outlier_is_outlier" in df.columns


def test_outliers_nonexistent_file():
    args = make_args(file="nonexistent.csv")
    exit_code = run(args)
    assert exit_code == 2
