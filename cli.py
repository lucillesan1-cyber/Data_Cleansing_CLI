#!/usr/bin/env python3
"""CSV Data Cleansing & Statistical Analysis CLI.

A command-line tool for quick CSV data profiling, cleaning, and statistical analysis.
"""

import argparse
import sys

# Import all command modules
from src.commands import info, missing, clean, stats, select, dedup, cast, outliers


def main() -> int:
    """Parse arguments and dispatch to the appropriate subcommand."""
    parser = argparse.ArgumentParser(
        prog="cli.py",
        description="CSV Data Cleansing & Statistical Analysis CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""examples:
  python cli.py info data.csv
  python cli.py missing data.csv --nonzero
  python cli.py clean data.csv --drop-na --output cleaned.csv
  python cli.py stats data.csv --transpose
  python cli.py select data.csv --columns name,age --output subset.csv
  python cli.py dedup data.csv --subset id --output deduped.csv
  python cli.py cast data.csv --auto --output casted.csv
  python cli.py outliers data.csv --method iqr --export marked.csv
        """,
    )
    parser.add_argument("--encoding", help="CSV file encoding (default: auto-detect)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Verbose output")

    subparsers = parser.add_subparsers(
        dest="command",
        title="commands",
        metavar="COMMAND",
        help="Available subcommands",
    )

    # Register all subcommands
    info.add_subparser(subparsers)
    missing.add_subparser(subparsers)
    clean.add_subparser(subparsers)
    stats.add_subparser(subparsers)
    select.add_subparser(subparsers)
    dedup.add_subparser(subparsers)
    cast.add_subparser(subparsers)
    outliers.add_subparser(subparsers)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return 1

    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n操作已取消")
        return 1
    except SystemExit:
        raise
    except Exception as e:
        print(f"[UnknownError] {e} → 如持续出现请提交 issue")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 5


if __name__ == "__main__":
    sys.exit(main())
