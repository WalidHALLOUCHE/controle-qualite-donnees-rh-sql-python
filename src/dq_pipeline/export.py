from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


POWERBI_VIEWS = [
    "vw_effectifs_service",
    "vw_absence_kpis_service",
    "vw_astreinte_kpis_service",
    "vw_data_quality_summary",
]


def export_views_to_csv(
    connection: sqlite3.Connection,
    export_dir: Path,
    view_names: list[str] | None = None,
) -> list[Path]:
    export_dir.mkdir(parents=True, exist_ok=True)
    exported_paths: list[Path] = []

    for view_name in view_names or POWERBI_VIEWS:
        cursor = connection.execute(f"SELECT * FROM {view_name}")
        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchall()
        export_path = export_dir / f"{view_name}.csv"

        with export_path.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(columns)
            writer.writerows([tuple(row) for row in rows])

        exported_paths.append(export_path)

    return exported_paths

