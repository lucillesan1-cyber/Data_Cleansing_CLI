"""Integration tests for commands/missing.py."""

import argparse
from src.commands.missing import run


def make_args(**kwargs):
    defaults = {"file": "", "encoding": None, "columns": None, "nonzero": False, "func": None}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_missing_valid_file(csv_file):
    args = make_args(file=str(csv_file))
    exit_code = run(args)
    assert exit_code == 0


def test_missing_with_columns(csv_file):
    args = make_args(file=str(csv_file), columns="name,age")
    exit_code = run(args)
    assert exit_code == 0


def test_missing_with_nonexistent_column(csv_file):
    args = make_args(file=str(csv_file), columns="name,fake_col")
    exit_code = run(args)
    assert exit_code == 3


def test_missing_nonexistent_file():
    args = make_args(file="nonexistent.csv")
    exit_code = run(args)
    assert exit_code == 2
