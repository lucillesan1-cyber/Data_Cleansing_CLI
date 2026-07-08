"""clean command — handle missing values (F3)."""

import argparse

from src.engine.io import load_csv, save_csv
from src.engine.missing import drop_na, fill_na
from src.utils import validate_columns


def add_subparser(subparsers) -> None:
    """Register the 'clean' subcommand."""
    parser = subparsers.add_parser(
        "clean",
        help="Handle missing values (drop or fill)",
        description="Drop rows with missing values or fill them using various strategies.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument("--output", required=True, help="Output CSV file path")
    parser.add_argument("--force", action="store_true", help="Overwrite output file if it exists")

    # Mutually exclusive strategy group
    strategy_group = parser.add_mutually_exclusive_group(required=True)
    strategy_group.add_argument("--drop-na", action="store_true", help="Drop rows with any missing values")
    strategy_group.add_argument("--fill-mean", help="Comma-separated columns to fill with mean")
    strategy_group.add_argument("--fill-median", help="Comma-separated columns to fill with median")
    strategy_group.add_argument("--fill-mode", help="Comma-separated columns to fill with mode")
    strategy_group.add_argument("--fill-value", nargs=2, metavar=("VALUE", "COLS"),
                                help="Fill VALUE in the comma-separated COLS")

    parser.add_argument(
        "--columns",
        help="Comma-separated columns to limit the operation to (for drop-na; fill-* already specify columns)",
    )
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the clean command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))
        before_rows = len(df)
        details = []

        # Determine columns for non-fill strategies
        limit_columns = None
        if args.columns:
            limit_columns = [c.strip() for c in args.columns.split(",")]
            invalid, suggestions = validate_columns(df, limit_columns)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3

        if args.drop_na:
            new_df, dropped = drop_na(df, columns=limit_columns)
            details.append(f"删除行: {dropped} ({dropped / before_rows * 100:.2f}%)")

        elif args.fill_mean:
            cols = [c.strip() for c in args.fill_mean.split(",")]
            invalid, suggestions = validate_columns(df, cols)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3
            new_df, fill_counts = fill_na(df, strategy="mean", columns=cols)
            for col, count in fill_counts.items():
                if count > 0:
                    details.append(f"均值填充: {col} ({count} cells)")

        elif args.fill_median:
            cols = [c.strip() for c in args.fill_median.split(",")]
            invalid, suggestions = validate_columns(df, cols)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3
            new_df, fill_counts = fill_na(df, strategy="median", columns=cols)
            for col, count in fill_counts.items():
                if count > 0:
                    details.append(f"中位数填充: {col} ({count} cells)")

        elif args.fill_mode:
            cols = [c.strip() for c in args.fill_mode.split(",")]
            invalid, suggestions = validate_columns(df, cols)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3
            new_df, fill_counts = fill_na(df, strategy="mode", columns=cols)
            for col, count in fill_counts.items():
                if count > 0:
                    details.append(f"众数填充: {col} ({count} cells)")

        elif args.fill_value:
            value, cols_str = args.fill_value
            cols = [c.strip() for c in cols_str.split(",")]
            invalid, suggestions = validate_columns(df, cols)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3
            new_df, fill_counts = fill_na(df, strategy="value", value=value, columns=cols)
            for col, count in fill_counts.items():
                if count > 0:
                    details.append(f"常数填充: {col} = {value} ({count} cells)")

        save_csv(new_df, args.output, force=args.force)

        print(f"[clean] 完成")
        for d in details:
            print(f"  {d}")
        print(f"  输出文件: {args.output}")
        print(f"  行数: {before_rows} → {len(new_df)}")

        return 0
    except (FileNotFoundError, ValueError, FileExistsError) as e:
        print(str(e))
        return 2 if isinstance(e, (FileNotFoundError, ValueError)) else 4
