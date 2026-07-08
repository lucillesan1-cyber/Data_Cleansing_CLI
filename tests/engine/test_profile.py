"""Tests for src/engine/profile.py."""

from src.engine.profile import profile


def test_profile(sample_df, csv_file):
    info = profile(sample_df, str(csv_file))
    assert info["rows"] == 25
    assert info["columns"] == 5
    assert isinstance(info["dtypes"], dict)
    assert len(info["dtypes"]) == 5
    assert "id" in info["dtypes"]
    assert info["file_size"] > 0
    assert info["memory_usage"] > 0


def test_profile_empty_df(empty_df, tmp_path):
    f = tmp_path / "empty.csv"
    f.write_text("a,b,c\n")
    info = profile(empty_df, str(f))
    assert info["rows"] == 0
    assert info["columns"] == 3
