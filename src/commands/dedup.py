"""dedup command — duplicate detection and removal (F6)."""

import argparse

from src.engine.io import load_csv, save_csv
from src.engine.dedup import detect_duplicates, drop_duplicates
from src.utils import validate_columns


def add_subparser(subparsers) -> None:
    """Register the 'dedup' subcommand."""
    parser = subparsers.add_parser(
        "dedup",
        help="Detect or remove duplicate rows",
        description="Find and optionally remove duplicate rows.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument("--subset", help="Comma-separated columns to check for duplicates (default: all)")
    parser.add_argument("--keep", choices=["first", "last", "false"], default="first",
                        help="Which duplicate to keep: first, last, or false (drop all)")
    parser.add_argument("--output", help="Output CSV file path (if not specified, read-only mode)")
    parser.add_argument("--force", action="store_true", help="Overwrite output file if it exists")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the dedup command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))

        subset = None
        if args.subset:
            subset = [c.strip() for c in args.subset.split(",")]
            invalid, suggestions = validate_columns(df, subset)
            if invalid:
                print(f"[警告] 以下列名不存在: {', '.join(invalid)}")
                for col, sug in suggestions.items():
                    if sug:
                        print(f"  '{col}' → 你是否想用: {', '.join(sug)}?")
                return 3

        info = detect_duplicates(df, subset=subset)

        if args.output:
            new_df, removed = drop_duplicates(df, subset=subset, keep=args.keep)
            save_csv(new_df, args.output, force=args.force)
            print(f"[dedup] 完成")
            print(f"  重复行: {removed} ({removed / info['total_rows'] * 100:.2f}%)")
            print(f"  唯一行: {len(new_df)}")
            print(f"  输出文件: {args.output}")
        else:
            print(f"[dedup] 检测结果 (只读模式)")
            print(f"  总行数: {info['total_rows']:,}")
            pct = info['duplicate_rows'] / info['total_rows'] * 100 if info['total_rows'] > 0 else 0
            print(f"  重复行: {info['duplicate_rows']:,} ({pct:.2f}%), "
                  f"其中唯一重复组: {info['unique_groups']:,}")
            print(f"  唯一行: {info['unique_rows']:,}")
            if info["duplicate_rows"] > 0:
                print("  提示: 指定 --output 以保存去重后的文件")

        return 0
    except (FileNotFoundError, ValueError, FileExistsError) as e:
        print(str(e))
        if isinstance(e, FileExistsError):
            return 4
        return 2
