"""Tests for src/engine/report.py."""

import json
from pathlib import Path
from src.engine.report import generate_report


def test_generate_markdown_report(tmp_path):
    out = tmp_path / "report.md"
    operations = [
        {
            "operation": "drop_na",
            "details": "删除缺失行",
            "before": {"rows": 100, "columns": 5},
            "after": {"rows": 90, "columns": 5},
        }
    ]
    generate_report(operations, str(out))
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "# Data Cleansing Report" in content
    assert "drop_na" in content
    assert "100" in content
    assert "90" in content


def test_generate_json_report(tmp_path):
    out = tmp_path / "report.json"
    operations = [
        {
            "operation": "fill_na",
            "details": "用均值填充 age 列",
            "before": {"missing_age": 10},
            "after": {"missing_age": 0},
        }
    ]
    generate_report(operations, str(out))
    assert out.exists()
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["operations"][0]["operation"] == "fill_na"
    assert "generated_at" in data
