"""cast command — data type conversion (F7)."""

import argparse

from src.engine.io import load_csv, save_csv
from src.engine.cast import auto_cast, cast_column
from src.utils import validate_columns


def add_subparser(subparsers) -> None:
    """Register the 'cast' subcommand."""
    parser = subparsers.add_parser(
        "cast",
        help="Convert column data types",
        description="Auto-detect and convert column types, or manually specify conversions.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument("--auto", action="store_true", help="Auto-detect and convert all object columns")
    parser.add_argument("--col", action="append", dest="manual_cols", metavar="NAME",
                        help="Column name for manual conversion (use with --to)")
    parser.add_argument("--to", action="append", dest="manual_types", metavar="TYPE",
                        help="Target type for manual conversion (int/float/str/datetime/category/bool)")
    parser.add_argument("--output", help="Output CSV file path (if not specified, read-only mode)")
    parser.add_argument("--force", action="store_true", help="Overwrite output file if it exists")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the cast command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))
        all_changes = []
        total_failed = 0

        # Auto-cast
        if args.auto:
            df, changes = auto_cast(df)
            all_changes.extend(changes)

        # Manual conversions
        if args.manual_cols and args.manual_types:
            if len(args.manual_cols) != len(args.manual_types):
                print("[参数错误] --col 和 --to 的数量必须一致")
                return 1

            for col, dtype in zip(args.manual_cols, args.manual_types):
                if col not in df.columns:
                    print(f"[警告] 列 '{col}' 不存在，跳过")
                    continue
                try:
                    df, change = cast_column(df, col, dtype)
                    all_changes.append(change)
                except ValueError as e:
                    print(f"[错误] {e}")
                    return 3

        if not all_changes:
            print("[cast] 无转换可执行")
            return 0

        # Report
        print(f"[cast] 转换结果")
        for change in all_changes:
            failed_msg = f" ({change['failed']} 个值无法转换)" if change.get("failed", 0) > 0 else " (全部成功)"
            print(f"  {change['column']}: {change['from_type']} → {change['to_type']}{failed_msg}")
            total_failed += change.get("failed", 0)

        if total_failed > 0:
            print(f"  警告: {total_failed} 行转换失败")

        # Save if output specified
        if args.output:
            save_csv(df, args.output, force=args.force)
            print(f"  输出文件: {args.output}")
        else:
            print("  提示: 指定 --output 以保存转换后的文件")

        return 0
    except (FileNotFoundError, ValueError, FileExistsError) as e:
        print(str(e))
        if isinstance(e, FileExistsError):
            return 4
        return 2
