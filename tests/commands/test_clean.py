"""Integration tests for commands/clean.py."""

import argparse
import pandas as pd
from src.commands.clean import run


def make_args(**kwargs):
    defaults = {
        "file": "", "encoding": None, "output": "",
        "force": False, "drop_na": False,
        "fill_mean": None, "fill_median": None,
        "fill_mode": None, "fill_value": None,
        "columns": None, "func": None,
    }
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_clean_drop_na(csv_file, tmp_path):
    out = tmp_path / "cleaned.csv"
    args = make_args(file=str(csv_file), output=str(out), drop_na=True)
    exit_code = run(args)
    assert exit_code == 0
    assert out.exists()
    df = pd.read_csv(out)
    assert df.isna().sum().sum() == 0


def test_clean_fill_mean(csv_file, tmp_path):
    out = tmp_path / "filled.csv"
    args = make_args(file=str(csv_file), output=str(out), fill_mean="age")
    exit_code = run(args)
    assert exit_code == 0
    df = pd.read_csv(out)
    assert df["age"].isna().sum() == 0


def test_clean_fill_median(csv_file, tmp_path):
    out = tmp_path / "filled.csv"
    args = make_args(file=str(csv_file), output=str(out), fill_median="age")
    exit_code = run(args)
    assert exit_code == 0
    df = pd.read_csv(out)
    assert df["age"].isna().sum() == 0


def test_clean_fill_value(csv_file, tmp_path):
    out = tmp_path / "filled.csv"
    args = make_args(file=str(csv_file), output=str(out), fill_value=["Unknown", "name"])
    exit_code = run(args)
    assert exit_code == 0
    df = pd.read_csv(out)
    assert df["name"].isna().sum() == 0


def test_clean_overwrite_protection(csv_file, tmp_path):
    out = tmp_path / "existing.csv"
    out.write_text("data")
    args = make_args(file=str(csv_file), output=str(out), drop_na=True, force=False)
    exit_code = run(args)
    assert exit_code == 4


def test_clean_overwrite_force(csv_file, tmp_path):
    out = tmp_path / "existing.csv"
    out.write_text("data")
    args = make_args(file=str(csv_file), output=str(out), drop_na=True, force=True)
    exit_code = run(args)
    assert exit_code == 0


def test_clean_invalid_column(csv_file, tmp_path):
    out = tmp_path / "out.csv"
    args = make_args(file=str(csv_file), output=str(out), fill_mean="fake_col")
    exit_code = run(args)
    assert exit_code == 3  # column validation should return error code 3
