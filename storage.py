from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "applications.db"

STATUSES = ["进行中", "已通过", "已终止", "已拒绝", "已放弃"]
DEFAULT_STAGES = ["已投递", "笔试", "一面", "二面", "三面", "HR 面", "Offer", "已终止"]


def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company TEXT NOT NULL,
                position TEXT NOT NULL,
                recruitment_batch TEXT NOT NULL DEFAULT '正式批',
                applied_date TEXT,
                application_link TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT '进行中',
                stage TEXT NOT NULL DEFAULT '已投递',
                written_test TEXT DEFAULT '',
                interview_round TEXT DEFAULT '',
                interview_date TEXT DEFAULT '',
                experience TEXT DEFAULT '',
                termination_reason TEXT DEFAULT '',
                notes TEXT DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        ensure_column(conn, "applications", "recruitment_batch", "TEXT NOT NULL DEFAULT '正式批'")
        ensure_column(conn, "applications", "application_link", "TEXT DEFAULT ''")
        conn.execute(
            """
            CREATE TRIGGER IF NOT EXISTS applications_updated_at
            AFTER UPDATE ON applications
            FOR EACH ROW
            BEGIN
                UPDATE applications
                SET updated_at = CURRENT_TIMESTAMP
                WHERE id = OLD.id;
            END
            """
        )


def ensure_column(conn: sqlite3.Connection, table: str, column: str, definition: str) -> None:
    columns = {row["name"] for row in conn.execute(f"PRAGMA table_info({table})").fetchall()}
    if column not in columns:
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")


def list_applications(db_path: Path | str = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    init_db(db_path)
    with get_connection(db_path) as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM applications
            ORDER BY
                CASE WHEN applied_date IS NULL OR applied_date = '' THEN 1 ELSE 0 END,
                applied_date DESC,
                updated_at DESC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_application(
    application_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> dict[str, Any] | None:
    init_db(db_path)
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
    return dict(row) if row else None


def create_application(data: dict[str, Any], db_path: Path | str = DEFAULT_DB_PATH) -> int:
    init_db(db_path)
    fields = [
        "company",
        "position",
        "recruitment_batch",
        "applied_date",
        "application_link",
        "status",
        "stage",
        "written_test",
        "interview_round",
        "interview_date",
        "experience",
        "termination_reason",
        "notes",
    ]
    values = {field: data.get(field, "") for field in fields}
    values["company"] = values["company"].strip()
    values["position"] = values["position"].strip()

    if not values["company"] or not values["position"]:
        raise ValueError("公司名称和岗位名称不能为空")

    placeholders = ", ".join("?" for _ in fields)
    columns = ", ".join(fields)
    with get_connection(db_path) as conn:
        cursor = conn.execute(
            f"INSERT INTO applications ({columns}) VALUES ({placeholders})",
            [values[field] for field in fields],
        )
        return int(cursor.lastrowid)


def update_application(
    application_id: int,
    data: dict[str, Any],
    db_path: Path | str = DEFAULT_DB_PATH,
) -> None:
    init_db(db_path)
    fields = [
        "company",
        "position",
        "recruitment_batch",
        "applied_date",
        "application_link",
        "status",
        "stage",
        "written_test",
        "interview_round",
        "interview_date",
        "experience",
        "termination_reason",
        "notes",
    ]
    values = {field: data.get(field, "") for field in fields}
    values["company"] = values["company"].strip()
    values["position"] = values["position"].strip()

    if not values["company"] or not values["position"]:
        raise ValueError("公司名称和岗位名称不能为空")

    assignments = ", ".join(f"{field} = ?" for field in fields)
    with get_connection(db_path) as conn:
        conn.execute(
            f"UPDATE applications SET {assignments} WHERE id = ?",
            [values[field] for field in fields] + [application_id],
        )


def delete_application(application_id: int, db_path: Path | str = DEFAULT_DB_PATH) -> None:
    init_db(db_path)
    with get_connection(db_path) as conn:
        conn.execute("DELETE FROM applications WHERE id = ?", (application_id,))
