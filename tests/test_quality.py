from __future__ import annotations

import sqlite3
from pathlib import Path

from dq_pipeline.database import apply_schema, apply_sql_script, connect, load_raw_data
from dq_pipeline.export import export_views_to_csv
from dq_pipeline.quality import (
    parse_quality_checks,
    run_quality_checks,
    save_quality_results,
    summarize_results,
)


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_parse_quality_checks() -> None:
    checks = parse_quality_checks((PROJECT_ROOT / "sql" / "02_quality_checks.sql").read_text())

    assert len(checks) == 10
    assert checks[0].name == "duplicate_employee_matricules"
    assert "failed_rows" in checks[0].query


def test_quality_checks_detect_sample_hr_issues(tmp_path: Path) -> None:
    connection = _build_hr_database(tmp_path / "warehouse.db")

    checks = parse_quality_checks((PROJECT_ROOT / "sql" / "02_quality_checks.sql").read_text())
    results = run_quality_checks(connection, checks)
    result_by_name = {result.name: result for result in results}

    assert result_by_name["duplicate_employee_matricules"].failed_rows == 1
    assert result_by_name["employees_without_valid_service"].failed_rows == 1
    assert result_by_name["invalid_work_time_pct"].failed_rows == 1
    assert result_by_name["future_hire_dates"].failed_rows == 1
    assert result_by_name["absences_without_employee"].failed_rows == 1
    assert result_by_name["invalid_absence_dates"].failed_rows == 2
    assert result_by_name["invalid_absence_type"].failed_rows == 1
    assert result_by_name["astreintes_without_employee"].failed_rows == 1
    assert result_by_name["invalid_astreinte_dates"].failed_rows == 1
    assert result_by_name["invalid_astreinte_type"].failed_rows == 0


def test_summary_counts_failed_checks(tmp_path: Path) -> None:
    connection = _build_hr_database(tmp_path / "warehouse.db")
    checks = parse_quality_checks((PROJECT_ROOT / "sql" / "02_quality_checks.sql").read_text())
    results = run_quality_checks(connection, checks)

    summary = summarize_results(results)

    assert summary == {
        "checks": 10,
        "passed": 1,
        "failed": 9,
        "critical_failures": 7,
    }


def test_powerbi_exports_are_created(tmp_path: Path) -> None:
    connection = _build_hr_database(tmp_path / "warehouse.db")
    checks = parse_quality_checks((PROJECT_ROOT / "sql" / "02_quality_checks.sql").read_text())
    results = run_quality_checks(connection, checks)
    save_quality_results(connection, results, generated_at="2026-04-28T00:00:00+00:00")
    apply_sql_script(connection, PROJECT_ROOT / "sql" / "03_views.sql")

    exported_paths = export_views_to_csv(connection, tmp_path / "powerbi")

    assert {path.name for path in exported_paths} == {
        "vw_effectifs_service.csv",
        "vw_absence_kpis_service.csv",
        "vw_astreinte_kpis_service.csv",
        "vw_data_quality_summary.csv",
    }
    assert all(path.exists() for path in exported_paths)


def _build_hr_database(db_path: Path) -> sqlite3.Connection:
    connection = connect(db_path)
    apply_schema(connection, PROJECT_ROOT / "sql" / "01_schema.sql")
    load_raw_data(connection, PROJECT_ROOT / "data" / "raw")
    return connection

