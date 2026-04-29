from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class QualityCheck:
    name: str
    severity: str
    description: str
    query: str


@dataclass(frozen=True)
class QualityResult:
    name: str
    severity: str
    description: str
    failed_rows: int

    @property
    def status(self) -> str:
        return "PASS" if self.failed_rows == 0 else "FAIL"


def parse_quality_checks(sql_text: str) -> list[QualityCheck]:
    checks: list[QualityCheck] = []
    metadata: dict[str, str] = {}
    query_lines: list[str] = []

    for raw_line in sql_text.splitlines():
        line = raw_line.strip()
        if line.startswith("-- check:"):
            if metadata or query_lines:
                checks.append(_build_check(metadata, query_lines))
                metadata = {}
                query_lines = []
            metadata["name"] = line.split(":", 1)[1].strip()
        elif line.startswith("-- severity:"):
            metadata["severity"] = line.split(":", 1)[1].strip()
        elif line.startswith("-- description:"):
            metadata["description"] = line.split(":", 1)[1].strip()
        elif line.startswith("--"):
            continue
        elif line:
            query_lines.append(raw_line)

    if metadata or query_lines:
        checks.append(_build_check(metadata, query_lines))

    return checks


def run_quality_checks(
    connection: sqlite3.Connection,
    checks: list[QualityCheck],
) -> list[QualityResult]:
    results: list[QualityResult] = []
    for check in checks:
        row = connection.execute(check.query).fetchone()
        failed_rows = int(row["failed_rows"] if row else 0)
        results.append(
            QualityResult(
                name=check.name,
                severity=check.severity,
                description=check.description,
                failed_rows=failed_rows,
            )
        )
    return results


def save_quality_results(
    connection: sqlite3.Connection,
    results: list[QualityResult],
    generated_at: str | None = None,
) -> str:
    generated_at = generated_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    rows = [
        (
            result.name,
            result.severity,
            result.status,
            result.failed_rows,
            result.description,
            generated_at,
        )
        for result in results
    ]

    connection.execute("DELETE FROM data_quality_results")
    connection.executemany(
        """
        INSERT INTO data_quality_results (
            check_name,
            severity,
            status,
            failed_rows,
            description,
            generated_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        rows,
    )
    connection.commit()
    return generated_at


def write_reports(results: list[QualityResult], markdown_path: Path, json_path: Path) -> None:
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.parent.mkdir(parents=True, exist_ok=True)

    generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    payload = {
        "generated_at": generated_at,
        "summary": summarize_results(results),
        "results": [asdict(result) | {"status": result.status} for result in results],
    }

    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    markdown_path.write_text(render_markdown_report(payload), encoding="utf-8")


def summarize_results(results: list[QualityResult]) -> dict[str, int]:
    return {
        "checks": len(results),
        "passed": sum(result.status == "PASS" for result in results),
        "failed": sum(result.status == "FAIL" for result in results),
        "critical_failures": sum(
            result.status == "FAIL" and result.severity == "critical" for result in results
        ),
    }


def render_markdown_report(payload: dict) -> str:
    summary = payload["summary"]
    lines = [
        "# Data Quality Report",
        "",
        f"Generated at: `{payload['generated_at']}`",
        "",
        "## Summary",
        "",
        f"- Checks: {summary['checks']}",
        f"- Passed: {summary['passed']}",
        f"- Failed: {summary['failed']}",
        f"- Critical failures: {summary['critical_failures']}",
        "",
        "## Results",
        "",
        "| Check | Severity | Status | Failed rows | Description |",
        "| --- | --- | --- | ---: | --- |",
    ]

    for result in payload["results"]:
        lines.append(
            "| {name} | {severity} | {status} | {failed_rows} | {description} |".format(
                **result
            )
        )

    lines.append("")
    return "\n".join(lines)


def _build_check(metadata: dict[str, str], query_lines: list[str]) -> QualityCheck:
    missing = {"name", "severity", "description"} - metadata.keys()
    if missing:
        raise ValueError(f"Missing quality check metadata: {', '.join(sorted(missing))}")

    query = "\n".join(query_lines).strip().rstrip(";")
    if not query:
        raise ValueError(f"Quality check {metadata['name']} has no SQL query")

    return QualityCheck(
        name=metadata["name"],
        severity=metadata["severity"],
        description=metadata["description"],
        query=query,
    )
