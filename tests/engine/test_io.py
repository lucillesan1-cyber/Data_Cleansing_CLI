"""Tests for src/engine/io.py."""

import pytest
import pandas as pd
from src.engine.io import load_csv, save_csv


def test_load_csv_valid(csv_file):
    df = load_csv(str(csv_file))
    assert not df.empty
    assert len(df) == 25
    assert "id" in df.columns


def test_load_csv_nonexistent():
    with pytest.raises(FileNotFoundError):
        load_csv("nonexistent_file.csv")


def test_load_csv_empty_file(tmp_path):
    f = tmp_path / "empty.csv"
    f.write_text("")
    with pytest.raises(ValueError):
        load_csv(str(f))


def test_save_csv(tmp_path, sample_df):
    out = tmp_path / "output.csv"
    save_csv(sample_df, str(out))
    assert out.exists()
    df = pd.read_csv(out)
    assert len(df) == len(sample_df)


def test_save_csv_overwrite_protection(tmp_path, sample_df):
    out = tmp_path / "output.csv"
    save_csv(sample_df, str(out))
    with pytest.raises(FileExistsError):
        save_csv(sample_df, str(out), force=False)


def test_save_csv_overwrite_force(tmp_path, sample_df):
    out = tmp_path / "output.csv"
    save_csv(sample_df, str(out))
    # Should not raise
    save_csv(sample_df, str(out), force=True)
