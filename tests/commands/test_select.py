"""Integration tests for commands/select.py."""

import argparse
import pandas as pd
from src.commands.select import run


def make_args(**kwargs):
    defaults = {
        "file": "", "encoding": None, "output": "",
        "force": False, "columns": None, "exclude": None, "func": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_select_columns(csv_file, tmp_path):
    out = tmp_path / "selected.csv"
    args = make_args(file=str(csv_file), output=str(out), columns="id,name")
    exit_code = run(args)
    assert exit_code == 0
    df = pd.read_csv(out)
    assert list(df.columns) == ["id", "name"]


def test_exclude_columns(csv_file, tmp_path):
    out = tmp_path / "excluded.csv"
    args = make_args(file=str(csv_file), output=str(out), exclude="id")
    exit_code = run(args)
    assert exit_code == 0
    df = pd.read_csv(out)
    assert "id" not in df.columns


def test_select_invalid_column(csv_file, tmp_path):
    out = tmp_path / "out.csv"
    args = make_args(file=str(csv_file), output=str(out), columns="id,fake_col")
    exit_code = run(args)
    assert exit_code == 3


def test_select_overwrite_protection(csv_file, tmp_path):
    out = tmp_path / "existing.csv"
    out.write_text("data")
    args = make_args(file=str(csv_file), output=str(out), columns="id", force=False)
    exit_code = run(args)
    assert exit_code == 4
