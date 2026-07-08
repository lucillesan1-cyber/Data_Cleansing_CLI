"""Integration tests for commands/info.py."""

import argparse
import pytest
from src.commands.info import run


def make_args(**kwargs):
    """Create an argparse.Namespace with defaults for the info command."""
    defaults = {"file": "", "encoding": None, "func": None}
    defaults.update(kwargs)
    return argparse.Namespace(**defaults)


def test_info_valid_file(csv_file):
    args = make_args(file=str(csv_file))
    exit_code = run(args)
    assert exit_code == 0


def test_info_nonexistent_file():
    args = make_args(file="nonexistent.csv")
    exit_code = run(args)
    assert exit_code == 2
