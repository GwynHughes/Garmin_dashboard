"""SQLite schema. Leading commas style. Sources: intervals_icu, garmin, myfitnesspal."""
from __future__ import annotations

import sqlite3
from pathlib import Path

from config import get_database_path


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    path = db_path or get_database_path()
    if path != Path(":memory:"):
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(conn: sqlite3.Connection | None = None) -> None:
    db_path = get_database_path()
    if db_path != Path(":memory:"):
        db_path.parent.mkdir(parents=True, exist_ok=True)
    own_conn = conn is None
    if conn is None:
        conn = get_connection(db_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT
          , source TEXT NOT NULL
          , external_id TEXT NOT NULL
          , activity_date TEXT NOT NULL
          , activity_type TEXT
          , name TEXT
          , distance_km REAL
          , duration_sec INTEGER
          , load REAL
          , UNIQUE(source, external_id)
        )
    """)
    cur.execute("""
        CREATE INDEX IF NOT EXISTS idx_activities_source_date
        ON activities(source, activity_date)
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sleep (
            id INTEGER PRIMARY KEY AUTOINCREMENT
          , source TEXT NOT NULL
          , sleep_date TEXT NOT NULL
          , total_minutes INTEGER
          , deep_minutes INTEGER
          , light_minutes INTEGER
          , rem_minutes INTEGER
          , awake_minutes INTEGER
          , bedtime_utc TEXT
          , waketime_utc TEXT
          , score REAL
          , UNIQUE(source, sleep_date)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS health_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT
          , source TEXT NOT NULL
          , metric_date TEXT NOT NULL
          , metric_type TEXT NOT NULL
          , value REAL
          , UNIQUE(source, metric_date, metric_type)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS strength_sets (
            id INTEGER PRIMARY KEY AUTOINCREMENT
          , source TEXT NOT NULL
          , external_id TEXT NOT NULL
          , activity_date TEXT NOT NULL
          , exercise_name TEXT
          , weight_kg REAL NOT NULL
          , reps INTEGER NOT NULL
          , UNIQUE(source, external_id)
        )
    """)
    cur.execute("""
        CREATE INDEX IF NOT EXISTS idx_strength_source_date
        ON strength_sets(source, activity_date)
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS nutrition_daily (
            id INTEGER PRIMARY KEY AUTOINCREMENT
          , source TEXT NOT NULL
          , diary_date TEXT NOT NULL
          , calories_kcal REAL
          , protein_g REAL
          , carbs_g REAL
          , fat_g REAL
          , UNIQUE(source, diary_date)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sync_state (
            source TEXT NOT NULL
          , cursor_key TEXT NOT NULL
          , cursor_value TEXT NOT NULL
          , updated_at TEXT DEFAULT CURRENT_TIMESTAMP
          , PRIMARY KEY(source, cursor_key)
        )
    """)

    conn.commit()
    if own_conn:
        conn.close()


if __name__ == "__main__":
    init_db()
