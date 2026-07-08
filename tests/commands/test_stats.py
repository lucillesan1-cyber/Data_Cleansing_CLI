"""Integration tests for commands/stats.py."""

import argparse
from src.commands.stats import run


def make_args(**kwargs):
    defaults = {"file": "", "encoding": None, "columns": None, "transpose": False, "func": None}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_stats_valid_file(csv_file):
    args = make_args(file=str(csv_file))
    exit_code = run(args)
    assert exit_code == 0


def test_stats_with_columns(csv_file):
    args = make_args(file=str(csv_file), columns="age,score")
    exit_code = run(args)
    assert exit_code == 0


def test_stats_transpose(csv_file):
    args = make_args(file=str(csv_file), transpose=True)
    exit_code = run(args)
    assert exit_code == 0


def test_stats_nonexistent_file():
    args = make_args(file="nonexistent.csv")
    exit_code = run(args)
    assert exit_code == 2
