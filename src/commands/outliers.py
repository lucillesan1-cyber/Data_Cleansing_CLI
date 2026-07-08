"""outliers command — outlier detection (F8)."""

import argparse

from src.engine.io import load_csv, save_csv
from src.engine.outliers import detect_outliers_iqr, detect_outliers_zscore, outlier_summary


def add_subparser(subparsers) -> None:
    """Register the 'outliers' subcommand."""
    parser = subparsers.add_parser(
        "outliers",
        help="Detect outliers using IQR or Z-score",
        description="Mark and report outliers in numeric columns.",
    )
    parser.add_argument("file", help="Path to the CSV file")
    parser.add_argument(
        "--method", choices=["iqr", "zscore"], default="iqr",
        help="Detection method: iqr (default) or zscore",
    )
    parser.add_argument("--threshold", type=float, default=3.0,
                        help="Z-score threshold (only for zscore method, default: 3)")
    parser.add_argument("--columns", help="Comma-separated numeric columns (default: all numeric)")
    parser.add_argument("--export", help="Export CSV with _is_outlier marker columns")
    parser.add_argument("--force", action="store_true", help="Overwrite export file if it exists")
    parser.set_defaults(func=run)


def run(args: argparse.Namespace) -> int:
    """Execute the outliers command."""
    try:
        df = load_csv(args.file, encoding=getattr(args, "encoding", None))

        columns = None
        if args.columns:
            columns = [c.strip() for c in args.columns.split(",")]

        # Run detection
        if args.method == "zscore":
            marked_df = detect_outliers_zscore(df, threshold=args.threshold, columns=columns)
        else:
            marked_df = detect_outliers_iqr(df, columns=columns)

        # Summary
        summary = outlier_summary(df, columns=columns)
        print(f"[outliers] 检测结果 (方法: {args.method})")
        print(f"{'Column':<20} {'异常值数':<10} {'占比':<10}")
        print("-" * 40)
        for col, stats in summary.items():
            print(f"{col:<20} {stats['count']:<10} {stats['percent']:.2f}%")

        # Export
        if args.export:
            save_csv(marked_df, args.export, force=args.force)
            print(f"\n标记文件已导出: {args.export}")

        return 0
    except (FileNotFoundError, ValueError, FileExistsError) as e:
        print(str(e))
        if isinstance(e, FileExistsError):
            return 4
        return 2
