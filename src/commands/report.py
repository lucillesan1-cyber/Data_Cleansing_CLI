"""report command / integration — generates cleaning reports (F9).

This module provides a helper to add --report argument to other commands
that produce output files (clean, dedup, cast, select, outliers).
"""

import argparse

from src.engine.report import generate_report


def add_report_argument(parser) -> None:
    """Add --report argument to a parser for commands that can generate reports."""
    parser.add_argument(
        "--report",
        help="Generate a cleaning report (.md for Markdown, .json for JSON)",
    )


def handle_report(args: argparse.Namespace, operations: list[dict]) -> None:
    """Generate a report if --report was specified.

    Args:
        args: Parsed arguments.
        operations: List of operation dicts to include in the report.
    """
    if getattr(args, "report", None):
        generate_report(
            operations=operations,
            output_path=args.report,
            file_path=getattr(args, "file", None),
        )
        print(f"报告已生成: {args.report}")
