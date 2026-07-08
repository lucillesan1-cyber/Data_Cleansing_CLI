"""info command — show basic file info (F1)."""

import argparse

from src.engine.io import load_csv
from src.engine.profile import profile
from src.utils import human_size


def add_subparser(subparsers) -> None:
    """Register the 'info' subcommand."""
    parser = subparsers.add_parser(
        "info",
        help="Show basic file info (rows, columns, dtypes)",
        description="Display row/column counts, data types, file size, and memory usage.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the info command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))
        info = profile(df, args.file)

        print(f"File: {info['file']}")
        print(f"Rows: {info['rows']:,}   Columns: {info['columns']}   "
              f"Size: {human_size(info['file_size'])}   "
              f"Memory: {human_size(info['memory_usage'])}")
        print()

        # Column details table
        header = f"{'Column':<20} {'Dtype':<15} {'Non-Null':<10}"
        print(header)
        print("-" * len(header))
        for col_name, dtype in info["dtypes"].items():
            non_null = df[col_name].notna().sum()
            print(f"{col_name:<20} {dtype:<15} {non_null:<10}")

        return 0
    except (FileNotFoundError, ValueError) as e:
        print(str(e))
        return 2
