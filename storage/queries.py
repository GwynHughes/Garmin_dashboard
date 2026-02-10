"""Queries and upserts. Leading commas style. Parameterized only."""
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from config import get_database_path
from storage.schema import get_connection, init_db


def get_db_path() -> Path:
    return get_database_path()


def _ensure_db() -> sqlite3.Connection:
    path = get_database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = get_connection(path)
    init_db(conn)
    return conn


def upsert_activity(
    source: str,
    external_id: str,
    activity_date: str,
    activity_type: str | None,
    name: str | None,
    distance_km: float | None,
    duration_sec: int | None,
    load: float | None,
) -> None:
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO activities (
            source
          , external_id
          , activity_date
          , activity_type
          , name
          , distance_km
          , duration_sec
          , load
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(source, external_id) DO UPDATE SET
            activity_date = excluded.activity_date
          , activity_type = excluded.activity_type
          , name = excluded.name
          , distance_km = excluded.distance_km
          , duration_sec = excluded.duration_sec
          , load = excluded.load
    """, (source, external_id, activity_date, activity_type, name, distance_km, duration_sec, load))
    conn.commit()
    conn.close()


def upsert_sleep(
    source: str,
    sleep_date: str,
    total_minutes: int | None,
    deep_minutes: int | None = None,
    light_minutes: int | None = None,
    rem_minutes: int | None = None,
    awake_minutes: int | None = None,
    bedtime_utc: str | None = None,
    waketime_utc: str | None = None,
    score: float | None = None,
) -> None:
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO sleep (
            source
          , sleep_date
          , total_minutes
          , deep_minutes
          , light_minutes
          , rem_minutes
          , awake_minutes
          , bedtime_utc
          , waketime_utc
          , score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(source, sleep_date) DO UPDATE SET
            total_minutes = excluded.total_minutes
          , deep_minutes = excluded.deep_minutes
          , light_minutes = excluded.light_minutes
          , rem_minutes = excluded.rem_minutes
          , awake_minutes = excluded.awake_minutes
          , bedtime_utc = excluded.bedtime_utc
          , waketime_utc = excluded.waketime_utc
          , score = excluded.score
    """, (
        source, sleep_date, total_minutes, deep_minutes, light_minutes,
        rem_minutes, awake_minutes, bedtime_utc, waketime_utc, score,
    ))
    conn.commit()
    conn.close()


def upsert_health_metric(source: str, metric_date: str, metric_type: str, value: float | None) -> None:
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO health_metrics (source, metric_date, metric_type, value)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(source, metric_date, metric_type) DO UPDATE SET value = excluded.value
    """, (source, metric_date, metric_type, value))
    conn.commit()
    conn.close()


def upsert_strength_set(
    source: str,
    external_id: str,
    activity_date: str,
    exercise_name: str | None,
    weight_kg: float,
    reps: int,
) -> None:
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO strength_sets (
            source
          , external_id
          , activity_date
          , exercise_name
          , weight_kg
          , reps
        ) VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(source, external_id) DO UPDATE SET
            activity_date = excluded.activity_date
          , exercise_name = excluded.exercise_name
          , weight_kg = excluded.weight_kg
          , reps = excluded.reps
    """, (source, external_id, activity_date, exercise_name, weight_kg, reps))
    conn.commit()
    conn.close()


def upsert_nutrition_daily(
    source: str,
    diary_date: str,
    calories_kcal: float | None,
    protein_g: float | None,
    carbs_g: float | None = None,
    fat_g: float | None = None,
) -> None:
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO nutrition_daily (source, diary_date, calories_kcal, protein_g, carbs_g, fat_g)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(source, diary_date) DO UPDATE SET
            calories_kcal = excluded.calories_kcal
          , protein_g = excluded.protein_g
          , carbs_g = excluded.carbs_g
          , fat_g = excluded.fat_g
    """, (source, diary_date, calories_kcal, protein_g, carbs_g, fat_g))
    conn.commit()
    conn.close()


def get_sync_cursor(source: str, cursor_key: str) -> str | None:
    conn = get_connection(get_database_path())
    cur = conn.cursor()
    cur.execute(
        "SELECT cursor_value FROM sync_state WHERE source = ? AND cursor_key = ?",
        (source, cursor_key),
    )
    row = cur.fetchone()
    conn.close()
    return row["cursor_value"] if row else None


def set_sync_cursor(source: str, cursor_key: str, cursor_value: str) -> None:
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO sync_state (source, cursor_key, cursor_value, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(source, cursor_key) DO UPDATE SET
            cursor_value = excluded.cursor_value
          , updated_at = CURRENT_TIMESTAMP
    """, (source, cursor_key, cursor_value))
    conn.commit()
    conn.close()


def delete_sync_cursor(source: str, cursor_key: str) -> None:
    """Remove a sync cursor so the next sync re-fetches from the beginning of the range."""
    conn = _ensure_db()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM sync_state WHERE source = ? AND cursor_key = ?",
        (source, cursor_key),
    )
    conn.commit()
    conn.close()


def get_activities(source: str, start_date: str, end_date: str) -> list[dict[str, Any]]:
    conn = get_connection(get_database_path())
    cur = conn.cursor()
    cur.execute("""
        SELECT
            external_id
          , activity_date
          , activity_type
          , name
          , distance_km
          , duration_sec
          , load
        FROM activities
        WHERE source = ? AND activity_date >= ? AND activity_date <= ?
        ORDER BY activity_date DESC
    """, (source, start_date, end_date))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_sleep(source: str, start_date: str, end_date: str) -> list[dict[str, Any]]:
    conn = get_connection(get_database_path())
    cur = conn.cursor()
    cur.execute("""
        SELECT
            sleep_date
          , total_minutes
          , deep_minutes
          , light_minutes
          , rem_minutes
          , awake_minutes
          , bedtime_utc
          , waketime_utc
          , score
        FROM sleep
        WHERE source = ? AND sleep_date >= ? AND sleep_date <= ?
        ORDER BY sleep_date DESC
    """, (source, start_date, end_date))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_strength_sets(source: str, start_date: str, end_date: str) -> list[dict[str, Any]]:
    conn = get_connection(get_database_path())
    cur = conn.cursor()
    cur.execute("""
        SELECT
            external_id
          , activity_date
          , exercise_name
          , weight_kg
          , reps
        FROM strength_sets
        WHERE source = ? AND activity_date >= ? AND activity_date <= ?
        ORDER BY activity_date DESC
    """, (source, start_date, end_date))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_last_strength_activities(
    source: str,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Last N distinct strength activities (by date and activity id), each with its sets."""
    conn = get_connection(get_database_path())
    cur = conn.cursor()
    cur.execute("""
        SELECT
            activity_date
          , CASE WHEN INSTR(external_id, '_') > 0
                 THEN SUBSTR(external_id, 1, INSTR(external_id, '_') - 1)
                 ELSE external_id
            END AS activity_id
        FROM strength_sets
        WHERE source = ?
        GROUP BY activity_date, activity_id
        ORDER BY activity_date DESC, activity_id DESC
        LIMIT ?
    """, (source, limit))
    rows = cur.fetchall()
    out: list[dict[str, Any]] = []
    for r in rows:
        row = dict(r)
        act_date = row["activity_date"]
        act_id = row["activity_id"]
        cur.execute("""
            SELECT
                exercise_name
              , weight_kg
              , reps
            FROM strength_sets
            WHERE source = ? AND activity_date = ?
              AND (external_id = ? OR external_id LIKE ?)
            ORDER BY external_id
        """, (source, act_date, act_id, f"{act_id}_%"))
        sets_rows = cur.fetchall()
        out.append({
            "activity_date": act_date,
            "activity_id": act_id,
            "sets": [dict(s) for s in sets_rows],
        })
    conn.close()
    return out


def get_nutrition_daily(source: str, start_date: str, end_date: str) -> list[dict[str, Any]]:
    conn = get_connection(get_database_path())
    cur = conn.cursor()
    cur.execute("""
        SELECT
            diary_date
          , calories_kcal
          , protein_g
          , carbs_g
          , fat_g
        FROM nutrition_daily
        WHERE source = ? AND diary_date >= ? AND diary_date <= ?
        ORDER BY diary_date DESC
    """, (source, start_date, end_date))
    rows = cur.fetchall()
    conn.close()
    return [dict(r) for r in rows]
