"""select command — column selection (F5)."""

import argparse

from src.engine.io import load_csv, save_csv
from src.engine.select import select_columns, exclude_columns
from src.utils import validate_columns


def add_subparser(subparsers) -> None:
    """Register the 'select' subcommand."""
    parser = subparsers.add_parser(
        "select",
        help="Select or exclude columns",
        description="Keep only specified columns, or exclude specified columns.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument("--output", required=True, help="Output CSV file path")
    parser.add_argument("--force", action="store_true", help="Overwrite output file if it exists")

    mode_group = parser.add_mutually_exclusive_group(required=True)
    mode_group.add_argument("--columns", help="Comma-separated columns to KEEP")
    mode_group.add_argument("--exclude", help="Comma-separated columns to EXCLUDE")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the select command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))

        if args.columns:
            cols = [c.strip() for c in args.columns.split(",")]
            invalid, suggestions = validate_columns(df, cols)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3
            new_df = select_columns(df, cols)
        else:
            cols = [c.strip() for c in args.exclude.split(",")]
            invalid, suggestions = validate_columns(df, cols)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3
            new_df = exclude_columns(df, cols)

        save_csv(new_df, args.output, force=args.force)
        print(f"[select] 完成: {len(new_df)} 行 × {len(new_df.columns)} 列 → {args.output}")
        return 0
    except (FileNotFoundError, ValueError, FileExistsError) as e:
        print(str(e))
        if isinstance(e, FileExistsError):
            return 4
        return 2
