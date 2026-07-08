"""stats command — descriptive statistics (F4)."""

import argparse

from src.engine.io import load_csv
from src.engine.stats import describe


def add_subparser(subparsers) -> None:
    """Register the 'stats' subcommand."""
    parser = subparsers.add_parser(
        "stats",
        help="Descriptive statistics for numeric columns",
        description="Show count, mean, std, min, quartiles, and max for numeric columns.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument(
        "--columns",
        help="Comma-separated list of numeric columns (default: all numeric)",
    )
    parser.add_argument(
        "--transpose",
        action="store_true",
        help="Transpose output (statistics as columns)",
    )
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the stats command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))

        columns = None
        if args.columns:
            columns = [c.strip() for c in args.columns.split(",")]

        result = describe(df, columns=columns)

        if result.empty:
            print("没有数值列可用于统计。")
            return 0

        if args.transpose:
            result = result.transpose()

        # Format with aligned columns
        pd_result = result.round(2)
        print(pd_result.to_string())
        return 0
    except (FileNotFoundError, ValueError) as e:
        print(str(e))
        return 2
