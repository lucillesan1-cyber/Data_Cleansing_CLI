"""Integration tests for commands/cast.py."""

import argparse
import pytest
import pandas as pd
from src.commands.cast import run


@pytest.fixture
def cast_csv(tmp_path):
    """Create a CSV with object columns suitable for casting."""
    df = pd.DataFrame({
        "date_str": ["2024-01-01", "2024-02-01", "2024-03-01", "2024-04-01", "2024-05-01"],
        "cat_str": ["Alpha", "Alpha", "Beta", "Beta", "Alpha"],
        "num_str": ["1.5", "2.5", "3.5", "4.5", "5.5"],
    })
    p = tmp_path / "cast.csv"
    df.to_csv(p, index=False)
    return p


def make_args(**kwargs):
    defaults = {
        "file": "", "encoding": None, "auto": False,
        "manual_cols": None, "manual_types": None,
        "output": None, "force": False, "func": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_cast_auto(cast_csv):
    args = make_args(file=str(cast_csv), auto=True)
    exit_code = run(args)
    assert exit_code == 0


def test_cast_auto_with_output(cast_csv, tmp_path):
    out = tmp_path / "casted.csv"
    args = make_args(file=str(cast_csv), auto=True, output=str(out))
    exit_code = run(args)
    assert exit_code == 0
    assert out.exists()


def test_cast_manual_column(cast_csv):
    args = make_args(
        file=str(cast_csv),
        manual_cols=["date_str"],
        manual_types=["datetime"],
    )
    exit_code = run(args)
    assert exit_code == 0


def test_cast_mismatched_col_to(cast_csv):
    args = make_args(
        file=str(cast_csv),
        manual_cols=["date_str", "cat_str"],
        manual_types=["datetime"],  # only 1 type for 2 cols
    )
    exit_code = run(args)
    assert exit_code == 1


def test_cast_no_changes(cast_csv):
    # Without --auto or manual specs, no changes
    args = make_args(file=str(cast_csv))
    exit_code = run(args)
    assert exit_code == 0
