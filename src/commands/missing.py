"""missing command — analyze missing values (F2)."""

import argparse

from src.engine.io import load_csv
from src.engine.missing import missing_analysis
from src.utils import validate_columns


def add_subparser(subparsers) -> None:
    """Register the 'missing' subcommand."""
    parser = subparsers.add_parser(
        "missing",
        help="Analyze missing values per column",
        description="Show missing value counts and percentages for each column.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument(
        "--columns",
        help="Comma-separated list of columns to check (default: all)",
    )
    parser.add_argument(
        "--nonzero",
        action="store_true",
        help="Only show columns that have missing values",
    )
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the missing command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))

        columns = None
        if args.columns:
            columns = [c.strip() for c in args.columns.split(",")]
            invalid, suggestions = validate_columns(df, columns)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3

        result = missing_analysis(df, columns=columns)

        # Apply --nonzero filter
        if args.nonzero:
            result = result[result["missing"] > 0]

        if result.empty:
            print("所有列均无缺失值。")
            return 0

        # Format output
        header = f"{'Column':<20} {'Non-Null':<12} {'Missing':<10} {'Percent':<10}"
        print(header)
        print("-" * len(header))
        for _, row in result.iterrows():
            print(
                f"{row['column']:<20} "
                f"{row['non_null']:<12} "
                f"{row['missing']:<10} "
                f"{row['percent']:.2f}%"
            )

        return 0
    except (FileNotFoundError, ValueError) as e:
        print(str(e))
        return 2
