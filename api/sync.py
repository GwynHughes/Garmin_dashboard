"""Orchestrate sync from Intervals.icu, Garmin, MyFitnessPal. Idempotent; cursors in DB."""
from __future__ import annotations

import logging
from datetime import date, timedelta

from storage import init_db
from storage.queries import (
    get_sync_cursor,
    set_sync_cursor,
    upsert_activity,
    upsert_sleep,
    upsert_health_metric,
    upsert_strength_set,
    upsert_nutrition_daily,
)

logger = logging.getLogger(__name__)

INTERVALS_SOURCE = "intervals_icu"
GARMIN_SOURCE = "garmin"
MFP_SOURCE = "myfitnesspal"

# Backfill: 2 years
BACKFILL_DAYS = 730


def run_sync(
    intervals_athlete_id: str | None = None,
    intervals_api_key: str | None = None,
    garmin_email: str | None = None,
    garmin_password: str | None = None,
    mfp_access_token: str | None = None,
    mfp_user_id: str | None = None,
) -> None:
    """Run sync for all configured sources. Skip source if credentials missing."""
    init_db()

    if intervals_athlete_id and intervals_api_key:
        _sync_intervals_icu(intervals_athlete_id, intervals_api_key)
    else:
        logger.info("Skipping Intervals.icu: missing credentials")

    if garmin_email and garmin_password:
        _sync_garmin(garmin_email, garmin_password)
    else:
        logger.info("Skipping Garmin: missing credentials")

    if mfp_access_token and mfp_user_id:
        _sync_mfp(mfp_access_token, mfp_user_id)
    else:
        logger.info("Skipping MyFitnessPal: missing credentials")


def _sync_intervals_icu(athlete_id: str, api_key: str) -> None:
    from api.intervals_icu import fetch_activities

    cursor = get_sync_cursor(INTERVALS_SOURCE, "last_activity_date")
    end = date.today()
    if cursor:
        try:
            start = date.fromisoformat(cursor)
        except ValueError:
            start = end - timedelta(days=BACKFILL_DAYS)
    else:
        start = end - timedelta(days=BACKFILL_DAYS)

    logger.info("Intervals.icu sync %s to %s", start, end)
    chunk_days = 90
    current = start
    latest_date = cursor
    while current <= end:
        chunk_end = min(current + timedelta(days=chunk_days), end)
        try:
            activities = fetch_activities(athlete_id, api_key, current, chunk_end)
            for a in activities:
                upsert_activity(
                    INTERVALS_SOURCE,
                    a["external_id"],
                    a["activity_date"],
                    a.get("activity_type"),
                    a.get("name"),
                    a.get("distance_km"),
                    a.get("duration_sec"),
                    a.get("load"),
                )
                if (a["activity_date"] or "") > (latest_date or ""):
                    latest_date = a["activity_date"]
        except Exception as e:
            logger.exception("Intervals.icu chunk failed: %s", e)
            raise
        current = chunk_end + timedelta(days=1)

    if latest_date:
        set_sync_cursor(INTERVALS_SOURCE, "last_activity_date", latest_date)


def _sync_garmin(email: str, password: str) -> None:
    from api.garmin import GarminClient

    client = GarminClient(email, password)
    end = date.today()

    # Sleep: backfill up to 2 years
    cursor = get_sync_cursor(GARMIN_SOURCE, "last_sleep_date")
    if cursor:
        try:
            start = date.fromisoformat(cursor) + timedelta(days=1)
        except ValueError:
            start = end - timedelta(days=BACKFILL_DAYS)
    else:
        start = end - timedelta(days=BACKFILL_DAYS)
    d = start
    while d <= end:
        cdate = d.isoformat()
        sleep = client.get_sleep_for_date(cdate)
        if sleep and sleep.get("total_minutes") is not None:
            upsert_sleep(
                GARMIN_SOURCE,
                sleep["sleep_date"],
                sleep.get("total_minutes"),
                sleep.get("deep_minutes"),
                sleep.get("light_minutes"),
                sleep.get("rem_minutes"),
                sleep.get("awake_minutes"),
                sleep.get("bedtime_utc"),
                sleep.get("waketime_utc"),
                sleep.get("score"),
            )
        set_sync_cursor(GARMIN_SOURCE, "last_sleep_date", cdate)
        d += timedelta(days=1)

    # HR: last 90 days
    cursor = get_sync_cursor(GARMIN_SOURCE, "last_hr_date")
    start = end - timedelta(days=90) if not cursor else date.fromisoformat(cursor) + timedelta(days=1)
    if cursor:
        try:
            start = date.fromisoformat(cursor) + timedelta(days=1)
        except ValueError:
            start = end - timedelta(days=90)
    d = start
    while d <= end:
        cdate = d.isoformat()
        hr = client.get_heart_rates_for_date(cdate)
        if hr and isinstance(hr, dict):
            rhr = hr.get("restingHeartRate") or hr.get("restingHeartRateValue")
            if rhr is not None:
                upsert_health_metric(GARMIN_SOURCE, cdate, "resting_hr", float(rhr))
        set_sync_cursor(GARMIN_SOURCE, "last_hr_date", cdate)
        d += timedelta(days=1)

    # HRV: last 90 days
    cursor = get_sync_cursor(GARMIN_SOURCE, "last_hrv_date")
    start = end - timedelta(days=90) if not cursor else date.fromisoformat(cursor) + timedelta(days=1)
    if cursor:
        try:
            start = date.fromisoformat(cursor) + timedelta(days=1)
        except ValueError:
            start = end - timedelta(days=90)
    d = start
    while d <= end:
        cdate = d.isoformat()
        hrv = client.get_hrv_for_date(cdate)
        if hrv and isinstance(hrv, dict):
            val = hrv.get("hrvValue") or hrv.get("value")
            if val is not None:
                upsert_health_metric(GARMIN_SOURCE, cdate, "hrv", float(val))
        set_sync_cursor(GARMIN_SOURCE, "last_hrv_date", cdate)
        d += timedelta(days=1)

    # Strength activities: last 90 days
    cursor = get_sync_cursor(GARMIN_SOURCE, "last_strength_date")
    start = end - timedelta(days=90)
    if cursor:
        try:
            start = date.fromisoformat(cursor) + timedelta(days=1)
        except ValueError:
            pass
    if start <= end:
        sets_list = client.get_activities(start.isoformat(), end.isoformat())
        for s in sets_list:
            upsert_strength_set(
                GARMIN_SOURCE,
                s["external_id"],
                s["activity_date"],
                s.get("exercise_name"),
                s["weight_kg"],
                s["reps"],
            )
        set_sync_cursor(GARMIN_SOURCE, "last_strength_date", end.isoformat())


def _sync_mfp(access_token: str, user_id: str) -> None:
    from api.myfitnesspal import fetch_diary

    cursor = get_sync_cursor(MFP_SOURCE, "last_diary_date")
    if cursor:
        try:
            start = date.fromisoformat(cursor) + timedelta(days=1)
        except ValueError:
            start = date.today() - timedelta(days=BACKFILL_DAYS)
    else:
        start = date.today() - timedelta(days=BACKFILL_DAYS)
    end = date.today()

    logger.info("MFP sync %s to %s", start, end)
    d = start
    while d <= end:
        cdate = d.isoformat()
        row = fetch_diary(access_token, user_id, cdate)
        if row:
            upsert_nutrition_daily(
                MFP_SOURCE,
                row["diary_date"],
                row.get("calories_kcal"),
                row.get("protein_g"),
                row.get("carbs_g"),
                row.get("fat_g"),
            )
        set_sync_cursor(MFP_SOURCE, "last_diary_date", cdate)
        d += timedelta(days=1)
