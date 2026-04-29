from __future__ import annotations

import csv
import sqlite3
from pathlib import Path


def connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def apply_schema(connection: sqlite3.Connection, schema_path: Path) -> None:
    connection.executescript(schema_path.read_text(encoding="utf-8"))
    connection.commit()


def apply_sql_script(connection: sqlite3.Connection, script_path: Path) -> None:
    connection.executescript(script_path.read_text(encoding="utf-8"))
    connection.commit()


def load_csv(connection: sqlite3.Connection, table_name: str, csv_path: Path) -> int:
    with csv_path.open(newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        rows = list(reader)

    if not rows:
        return 0

    columns = list(rows[0].keys())
    placeholders = ", ".join(["?"] * len(columns))
    quoted_columns = ", ".join(columns)
    query = f"INSERT INTO {table_name} ({quoted_columns}) VALUES ({placeholders})"
    values = [[row[column] or None for column in columns] for row in rows]

    connection.executemany(query, values)
    connection.commit()
    return len(rows)


def load_raw_data(connection: sqlite3.Connection, raw_dir: Path) -> dict[str, int]:
    return {
        "services": load_csv(connection, "services", raw_dir / "services.csv"),
        "employes": load_csv(connection, "employes", raw_dir / "employes.csv"),
        "absences": load_csv(connection, "absences", raw_dir / "absences.csv"),
        "astreintes": load_csv(connection, "astreintes", raw_dir / "astreintes.csv"),
    }
