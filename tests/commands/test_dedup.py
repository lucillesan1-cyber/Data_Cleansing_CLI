"""Integration tests for commands/dedup.py."""

import argparse
import pytest
import pandas as pd
from src.commands.dedup import run


@pytest.fixture
def dup_csv(tmp_path):
    """Create a CSV file with duplicate rows."""
    df = pd.DataFrame({
        "id": [1, 2, 2, 3],
        "name": ["a", "b", "b", "c"],
        "val": [10, 20, 20, 30],
    })
    p = tmp_path / "dup.csv"
    df.to_csv(p, index=False)
    return p


def make_args(**kwargs):
    defaults = {
        "file": "", "encoding": None, "subset": None,
        "keep": "first", "output": None, "force": False, "func": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_dedup_detect_only(dup_csv):
    args = make_args(file=str(dup_csv))
    exit_code = run(args)
    assert exit_code == 0


def test_dedup_with_output(dup_csv, tmp_path):
    out = tmp_path / "deduped.csv"
    args = make_args(file=str(dup_csv), output=str(out))
    exit_code = run(args)
    assert exit_code == 0
    assert out.exists()
    df = pd.read_csv(out)
    assert len(df) == 3  # 4 rows - 1 duplicate


def test_dedup_invalid_subset(dup_csv):
    args = make_args(file=str(dup_csv), subset="fake_col")
    exit_code = run(args)
    assert exit_code == 3
