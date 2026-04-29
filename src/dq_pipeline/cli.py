from __future__ import annotations

import argparse
from pathlib import Path

from dq_pipeline.database import apply_schema, apply_sql_script, connect, load_raw_data
from dq_pipeline.export import export_views_to_csv
from dq_pipeline.quality import (
    parse_quality_checks,
    run_quality_checks,
    save_quality_results,
    write_reports,
)


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the HR data quality pipeline.")
    parser.add_argument("--raw-dir", type=Path, default=PROJECT_ROOT / "data" / "raw")
    parser.add_argument("--db-path", type=Path, default=PROJECT_ROOT / "data" / "warehouse.db")
    parser.add_argument("--schema", type=Path, default=PROJECT_ROOT / "sql" / "01_schema.sql")
    parser.add_argument("--checks", type=Path, default=PROJECT_ROOT / "sql" / "02_quality_checks.sql")
    parser.add_argument("--views", type=Path, default=PROJECT_ROOT / "sql" / "03_views.sql")
    parser.add_argument(
        "--markdown-report",
        type=Path,
        default=PROJECT_ROOT / "reports" / "data_quality_report.md",
    )
    parser.add_argument(
        "--json-report",
        type=Path,
        default=PROJECT_ROOT / "reports" / "data_quality_report.json",
    )
    parser.add_argument(
        "--powerbi-export-dir",
        type=Path,
        default=PROJECT_ROOT / "powerbi" / "export",
    )
    parser.add_argument(
        "--fail-on-critical",
        action="store_true",
        help="Return a non-zero exit code when a critical quality check fails.",
    )
    return parser


def main() -> int:
    args = build_parser().parse_args()

    with connect(args.db_path) as connection:
        apply_schema(connection, args.schema)
        loaded_rows = load_raw_data(connection, args.raw_dir)
        checks = parse_quality_checks(args.checks.read_text(encoding="utf-8"))
        results = run_quality_checks(connection, checks)
        save_quality_results(connection, results)
        apply_sql_script(connection, args.views)
        write_reports(results, args.markdown_report, args.json_report)
        exported_paths = export_views_to_csv(connection, args.powerbi_export_dir)

    failed = sum(result.status == "FAIL" for result in results)
    print(f"Loaded rows: {loaded_rows}")
    print(f"Quality checks: {len(results)} executed, {failed} failed")
    print(f"Markdown report: {args.markdown_report}")
    print(f"JSON report: {args.json_report}")
    print(f"Power BI exports: {[str(path) for path in exported_paths]}")
    has_critical_failure = any(
        result.severity == "critical" and result.status == "FAIL" for result in results
    )
    return 1 if args.fail_on_critical and has_critical_failure else 0


if __name__ == "__main__":
    raise SystemExit(main())
